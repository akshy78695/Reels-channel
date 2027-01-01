from toy import *
def area(name,loc,to,size,e,col,gl=False,cam=False): l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new(name,l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam; o.visible_glossy=gl; return o
def world(col,e): w=bpy.data.worlds.new('w'); C.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=e
def studio():
    world((.45,.42,.45),.35); area('k',(-4,-6,6),(0,0,1.5),2.5,520,(1,.83,.62),True); area('f',(5,-5,3),(0,0,1.3),4,150,(1,.9,.8)); area('r',(3,5,5),(0,0,1.6),2,480,(.75,.8,1)); v,f=[(-20,-20,-.2),(20,-20,-.2),(20,20,-.2),(-20,20,-.2)],[(0,1,2,3)]; mesh('fl',v,f,[plain('fl',(.30,.16,.09),.6)])
def cam(loc,to,lens,fs=None,foc=None): c=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); C.scene.camera=c; c.location=loc; c.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; c.data.sensor_width=36; c.data.sensor_fit='HORIZONTAL'; return c
def setup(w,h,spp):
    sc=C.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_prefilter=__import__('os').environ.get('PF','ACCURATE'); cy.max_bounces=int(__import__('os').environ.get('MB','6')); cy.diffuse_bounces=int(__import__('os').environ.get('DB','2')); cy.glossy_bounces=2; cy.transmission_bounces=4; cy.transparent_max_bounces=14; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4; cy.light_sampling_threshold=.02
    sc.render.use_persistent_data=True; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; sc.render.image_settings.file_format='PNG'
    sc.cycles_curves.shape='RIBBONS'
def render(p,w,h,spp): setup(w,h,spp); C.scene.render.filepath=p; bpy.ops.render.render(write_still=True)
