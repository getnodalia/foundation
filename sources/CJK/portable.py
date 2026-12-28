# SPDX-License-Identifier: MIT
"""Use native Linux libbrotli and HarfBuzz when their CLIs are absent."""
import ctypes as C
from ctypes.util import find_library
import shutil,json,subprocess
from fontTools.ttLib import TTFont
class Brotli:
    MODE_FONT=2
    @staticmethod
    def compress(data, mode):
        encoder=C.CDLL(find_library("brotlienc"))
        n=C.c_size_t(len(data)*2+1024)
        buf=C.create_string_buffer(n.value)
        if not encoder.BrotliEncoderCompress(9,22,mode,C.c_size_t(len(data)),data,C.byref(n),buf):
            raise ValueError('brotli encode')
        return buf.raw[:n.value]
    @staticmethod
    def decompress(data):
        decoder=C.CDLL(find_library("brotlidec"))
        n=C.c_size_t(64*1024*1024)
        buf=C.create_string_buffer(n.value)
        if decoder.BrotliDecoderDecompress(C.c_size_t(len(data)),data,C.byref(n),buf)!=1:
            raise ValueError('brotli decode')
        return buf.raw[:n.value]

def shape(path, strings):
    if shutil.which("hb-shape"):
        return subprocess.check_output(["hb-shape","--output-format=json",str(path)],input='\n'.join(strings)+'\n',text=True).splitlines()
    hb=C.CDLL(find_library("harfbuzz"))
    P,U,I,S=C.c_void_p,C.c_uint,C.c_int,C.c_char_p
    def fn(name,restype,*argtypes):
        f=getattr(hb,'hb_'+name); f.restype=restype; f.argtypes=argtypes
        return f
    blob=fn('blob_create_from_file_or_fail',P,S)(str(path).encode())
    if not blob:raise ValueError(path)
    face=fn('face_create',P,P,U)(blob,0)
    font=fn('font_create',P,P)(face)
    fn('ot_font_set_funcs',None,P)(font)
    buf=fn('buffer_create',P)()
    reset=fn('buffer_reset',None,P)
    add=fn('buffer_add_utf8',None,P,S,I,U,I)
    guess=fn('buffer_guess_segment_properties',None,P)
    run=fn('shape',None,P,P,P,U)
    infos=fn('buffer_get_glyph_infos',C.POINTER(U),P,C.POINTER(U))
    positions=fn('buffer_get_glyph_positions',C.POINTER(I),P,C.POINTER(U))
    with TTFont(path) as tt:names=tt.getGlyphOrder()
    result=[]
    try:
        for s in strings:
            reset(buf);add(buf,s.encode(),-1,0,-1);guess(buf);run(font,buf,None,0)
            n=U(0);info=infos(buf,C.byref(n));pos=positions(buf,C.byref(n))
            result.append(json.dumps([{'g':names[info[5*i]],'ax':pos[5*i],'dx':pos[5*i+2]} for i in range(n.value)]))
    finally:
        for name,obj in [('buffer',buf),('font',font),('face',face),('blob',blob)]:
            fn(name+'_destroy',None,P)(obj)
    return result
