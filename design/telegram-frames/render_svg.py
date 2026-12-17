import ctypes as c
from PIL import Image
r=c.CDLL('librsvg-2.so.2'); ca=c.CDLL('libcairo.so.2'); g=c.CDLL('libgobject-2.0.so.0')
P=c.c_void_p
def bind(lib,name,args,ret):
 f=getattr(lib,name); f.argtypes=args; f.restype=ret; return f
class Rect(c.Structure): _fields_=[(x,c.c_double) for x in ('x','y','width','height')]
load=bind(r,'rsvg_handle_new_from_file',[c.c_char_p,P],P)
render=bind(r,'rsvg_handle_render_document',[P,P,c.POINTER(Rect),P],c.c_int)
surf=bind(ca,'cairo_image_surface_create',[c.c_int,c.c_int,c.c_int],P)
ctx=bind(ca,'cairo_create',[P],P)
write=bind(ca,'cairo_surface_write_to_png',[P,c.c_char_p],c.c_int)
destroy=bind(ca,'cairo_destroy',[P],None); ds=bind(ca,'cairo_surface_destroy',[P],None)
unref=bind(g,'g_object_unref',[P],None)
def run(src,dst,w,h):
 handle=load(str(src).encode(),None); assert handle
 s=surf(0,w,h); cr=ctx(s)
 assert render(handle,cr,c.byref(Rect(0,0,w,h)),None)
 assert write(s,str(dst).encode())==0
 destroy(cr); ds(s); unref(handle)
if __name__=='__main__':
 import sys
 run(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
