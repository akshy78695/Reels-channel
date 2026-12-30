"""The same Hanuman and the same moment in four styles: writes one shots.json per style. Our own design, no film's or show's Hanuman."""
import json, os
WHO = ("young Lord Hanuman, very handsome and innocent, noble face with strong jaw, straight nose, kind warm brown eyes and a gentle closed-mouth smile, "
 "soft short golden-brown fur along his jaw and cheeks, long wavy dark brown hair, ornate carved gold crown, red and sandal-paste tilak on the forehead, gold hoop earrings, "
 "powerful broad muscular build, golden-brown skin, rudraksha beads and a gold necklace, sacred thread across the chest, saffron silk dhoti with gold border, long furry tail curling up behind him")
FULL = WHO + ". He stands tall, full body, holding up a whole rocky forested mountain with glowing green herbs on the open palm of his raised right hand, golden mace in his lowered left hand, moonlit night, war camp with tents and small fires far behind, low camera angle, full moon"
CLOSE = WHO + ". Close-up portrait, head and shoulders, he looks slightly to the side with tender eyes, warm firelight on one side of his face and cool moonlight on the other, night camp softly blurred behind"
ST = {
 'A': "live-action epic fantasy film still, photographed on a large-format cinema camera, real skin with pores, real fur and real hair strands, real silk, real hammered gold, natural light, shallow depth of field, anamorphic, rich film colour, highly realistic, not a cartoon, vertical, no text",
 'B': "breathtaking epic digital oil painting, Indian mythology concept art, realistic painted anatomy, visible confident brush strokes, glowing volumetric light, embers and mist, deep rich colours of gold, saffron and indigo, masterpiece, vertical, no text",
 'C': "high-budget hand-drawn 2D animated feature film still, clean elegant ink lines, crisp two-tone cel shading, dynamic anime-film lighting, richly painted detailed background, glowing sparks, vivid colours, vertical, no text",
 'D': "realistic 3D game cinematic render, highly detailed realistic human proportions, lifelike skin with fine pores, fine fur, individually lit hair strands, detailed silk and engraved gold, ray-traced light, dramatic mist, dark moody colour, vertical, no text",
}
for k, s in ST.items():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), k); os.makedirs(d, exist_ok=True)
    json.dump(dict(size=[768, 1344], style=s, ref_style=s, refs={}, shots=[
        dict(id=k + '-full', seed=21, prompt=FULL), dict(id=k + '-close', seed=22, size=[896, 1152], prompt=CLOSE), dict(id=k + '-full2', seed=57, prompt=FULL), dict(id=k + '-close2', seed=58, size=[896, 1152], prompt=CLOSE)]), open(d + '/shots.json', 'w'), indent=1)
