# SPDX-License-Identifier: MIT
import json,tempfile,csv,unittest
from pathlib import Path
from inventory import read,manifest,rows,all_rows
from atelier import inventory_diff
from build import require_masters
from additions import register,custom

class Workshop(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.file=self.root/'next.txt'
        self.stage=self.root/'stage'
        self.current=Path(manifest["file"]).read_text()
    def test_roundtrip(self):
        inventory_diff(Path(manifest["file"]),self.stage)
        data=json.loads((self.stage/"inventory.json").read_text())
        self.assertEqual(data["counts"],manifest["counts"])
        self.assertEqual(read(self.stage/data["file"]),all_rows)
        with self.assertRaises(FileExistsError):inventory_diff(Path(manifest["file"]),self.stage)
    def test_future(self):
        example="\U0001fc00"
        self.file.write_text(self.current.replace('# Version: '+manifest['version'],'# Version: 99.0')+f'\n# group: Objects\n# subgroup: tool\n1FC00 FE0F ; fully-qualified # {example}️ E99.0 fixture\n1FC00 ; unqualified # {example} E99.0 fixture\n')
        inventory_diff(self.file,self.stage)
        data=json.loads((self.stage/"inventory.json").read_text())
        self.assertEqual(len(read(self.stage/data['file'])),len(all_rows)+2)
        with (self.stage/'queue.csv').open() as f:
            self.assertEqual([x['action'] for x in csv.DictReader(f)],['draw','test spelling'])
        with self.assertRaises(ValueError):require_masters(data,custom)
        require_masters(data,{**custom,example:[1]})
        compile((self.stage/'draft.py').read_text(),'draft.py','exec')
    def test_invalid(self):
        for line in ['0041 ; unqualified # A E18.0 orphan','0031 ; component # A E18.0 invalid','one ; unqualified # ? E18.0 malformed','1F600 ; fully-qualified # 😀 E1.0 duplicate']:
            self.file.write_text(self.current+'\n'+line+'\n')
            with self.assertRaises(ValueError):inventory_diff(self.file,self.stage)
            self.assertFalse(self.stage.exists())
    def test_registration(self):
        from signature import disc
        with self.assertRaises(ValueError):register('bogus',disc("n",50,50,5))
        with self.assertRaises(ValueError):register("🫪",[])
        self.addCleanup(custom.pop,"🫪",None)
        register("🫪",disc("n",50,50,5))
        with self.assertRaises(ValueError):register("🫪️",disc("n",50,50,5))

if __name__=="__main__":unittest.main()