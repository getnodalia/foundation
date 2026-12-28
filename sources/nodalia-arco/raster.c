/* SPDX-License-Identifier: MIT
   FreeType pedantic bytecode check + optional grayscale proof at native scale. */
#include <ft2build.h>
#include FT_FREETYPE_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <png.h>
static unsigned char pixels[660][1060];
int main(int argc,char **argv){
 FT_Library lib;
 if(argc<2 || FT_Init_FreeType(&lib)) return 1;
 memset(pixels,255,sizeof pixels);
 int proof=!strcmp(argv[1],"proof"), loads=0;
 int sizes[]={9,10,11,12,13,14,15,16,17,18,19,20,24};
 for(int a=proof?3:1;a<argc;a++){
  FT_Face f;
  if(FT_New_Face(lib,argv[a],0,&f)) return 2;
  for(unsigned s=0;s<sizeof(sizes)/sizeof(*sizes);s++){
   int sz=sizes[s];
   if(FT_Set_Pixel_Sizes(f,0,sz)) return 3;
   int mode=FT_LOAD_NO_AUTOHINT | FT_LOAD_PEDANTIC | FT_LOAD_NO_BITMAP;
   if(!proof){
    for(int n=0;n<f->num_glyphs;n++){
     int err=FT_Load_Glyph(f,n,mode);
     if(err){fprintf(stderr,"%s index %d size %d err %d\n",argv[a],n,sz,err);return 4;}
     loads++;
    }
    continue;
   }
   if(sz>16||sz%2)continue;
   int x=10+((a-3)%2)*530, y=22+((a-3)/2)*161+((sz-10)/2)*36;
   const char *line="UserSettings  06:39  Il1i  aeo  69.86  { ff }";
   for(const char *p=line;*p;p++){
    if(FT_Load_Char(f,*p,mode|FT_LOAD_RENDER))return 5;
    FT_GlyphSlot glyph=f->glyph;
    FT_Bitmap bitmap=glyph->bitmap;
    for(int i=0;i<(int)bitmap.rows;i++)for(int j=0;j<(int)bitmap.width;j++){
     int u=x+glyph->bitmap_left+j,v=y-glyph->bitmap_top+i;
     if(u>=0&&u<1060&&v>=0&&v<660)pixels[v][u]=255-bitmap.buffer[i*bitmap.pitch+j];
    }
    x+=glyph->advance.x>>6;
   }
  }
  FT_Done_Face(f);
 }
 FT_Done_FreeType(lib);
 if(proof){
  png_image image={0};image.version=PNG_IMAGE_VERSION;image.width=1060;image.height=((argc-3+1)/2)*161;image.format=PNG_FORMAT_GRAY;
  if(image.height>660||!png_image_write_to_file(&image,argv[2],0,pixels,0,NULL))return 6;
 }else printf("%d glyph loads passed\n",loads);
 return 0;
}
