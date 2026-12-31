import torch,time,os
from diffusers.models.transformers.transformer_wan_vace import WanVACETransformer3DModel as M
torch.set_num_threads(4); torch.set_default_dtype(torch.bfloat16)
c=dict(patch_size=(1,2,2),num_attention_heads=40,attention_head_dim=128,in_channels=16,out_channels=16,text_dim=4096,freq_dim=256,ffn_dim=13824,cross_attn_norm=True,qk_norm='rms_norm_across_heads',vace_in_channels=96)
r={}
for nl,vl in((2,[0]),(3,[0])):
    m=M(num_layers=nl,vace_layers=vl,**c).eval(); x=torch.randn(1,16,14,84,48); v=torch.randn(1,96,14,84,48); e=torch.randn(1,512,4096)
    with torch.inference_mode():
        for k in range(2): t=time.time(); m(hidden_states=x,timestep=torch.tensor([500]),encoder_hidden_states=e,control_hidden_states=v,control_hidden_states_scale=torch.ones(1),return_dict=False); r[nl]=time.time()-t
    print(nl,vl,round(r[nl],1),flush=True); del m
b=r[3]-r[2]; print('one block',round(b,1),'s; one step about',round(b*48/60,1),'min; 4 steps',round(b*48*4/60,1),'min')
