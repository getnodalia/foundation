// SPDX-License-Identifier: MIT
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_COLOR_H
#include <stdio.h>
#include "out/expected.h"
int main(int argc,char **argv){
    FT_Library lib;
    if(argc != 2 || FT_Init_FreeType(&lib)) return 1;
    const int ppem[]={12,16,24,48};
    for (int i=1;i<argc;i++){
        FT_Face f;
        if(FT_New_Face(lib,argv[i],0,&f)||!FT_HAS_COLOR(f))return 2;
        for(unsigned j=0;j<sizeof(ppem)/sizeof(ppem[0]);j++){
            if(FT_Set_Pixel_Sizes(f,0,ppem[j]))return 3;
            int n=0;
            for(unsigned id=0;id<(unsigned)f->num_glyphs;id++){
                FT_LayerIterator iter={0}; FT_UInt layer,palette;
                if(!FT_Get_Color_Glyph_Layer(f,id,&layer,&palette,&iter))continue;
                if(FT_Load_Glyph(f,id,FT_LOAD_RENDER|FT_LOAD_COLOR|FT_LOAD_NO_HINTING))return 4;
                FT_Bitmap bitmap=f->glyph->bitmap;
                if(bitmap.pixel_mode!=FT_PIXEL_MODE_BGRA)return 5;
                int opaque=0;
                for(unsigned row=0;row<bitmap.rows;row++)
                    for(unsigned x=0;x<bitmap.width;x++)
                        if(bitmap.buffer[row*bitmap.pitch+4*x+3]>64)opaque++;
                if(opaque<3){fprintf(stderr,"empty glyph %u at %d px\n",id,ppem[j]);return 6;}
                n++;
            }
            if(n!=EXPECTED_EMOJI_COUNT)return 7;
            printf("%s %d px %d nonempty colour glyphs\n",argv[i],ppem[j],n);
        }
        FT_Done_Face(f);
    }
    FT_Done_FreeType(lib);
}
