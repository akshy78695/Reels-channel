"""Our own furry vanar Hanuman, film-quality animated 3D, one real expression. Original design: golden-brown fur, crown of beaten gold leaves, deep blue and saffron cloth."""
import json, os
WHO = ("Lord Hanuman as a noble vanar, a young adult monkey-faced hero with a short well-shaped bare tan muzzle, defined cheekbones and strong jaw, big innocent amber-brown eyes, thick dark expressive eyebrows, "
 "dense soft golden-brown fur over his head, broad shoulders, chest and thick arms, cream fur on his cheeks and chest, long wavy dark mane falling behind his small round ears, "
 "a slim crown made of beaten gold leaves, a vertical vermilion tilak line on his forehead, gold hoop earrings, brown rudraksha beads, sacred thread, massive powerful heroic muscular build, saffron dhoti with a deep blue sash")
ST = "still from a top-quality animated feature film, cinematic 3D character animation, individually groomed fur strands, subsurface skin, expressive appealing face acting, volumetric warm light with cool moonlit rim, shallow depth of field, rich detailed night background, vertical composition, no text, no watermark"
SC = {
 'a': WHO + ". Waist-up shot from slightly below. His one raised arm goes up out of the top of the frame carrying an enormous mountain on his palm; the colossal rocky underside of the mountain with hanging roots and glowing green herbs fills the whole sky above him. With his other hand he holds up one tiny glowing green leaf between two fingers and looks at it with a shy, sheepish, apologetic smile, eyebrows raised in the middle",
 'b': WHO + ". Medium close-up of his face, chest and shoulders. A tiny glowing green leaf has just landed on the tip of his nose and he looks down at it cross-eyed, surprised and delighted, eyebrows raised, mouth slightly open in a soft innocent smile. Behind and above him the gigantic dark mountain he is carrying fills the sky with hundreds of glowing herbs, his raised muscular arm disappears upward into it",
 'c': WHO + ". Wide low-angle hero shot. He stands barefoot in a moonlit war camp among tiny tents, one arm raised straight up, balancing a truly gigantic mountain many times bigger than himself on his open palm, forests, waterfalls and glowing herbs on it, filling the top two thirds of the picture. He looks down to one side with a proud but shy boyish smile, one long golden tail curling up beside him",
 'd': WHO + ". Emotional close-up portrait. Tears of love shine in his big eyes and he smiles softly with raised inner eyebrows, one hand pressed to his furry chest, firelight on his face, enormous mountain with glowing green herbs towering out of focus behind him against the moon",
}
for k, p in SC.items():
    for j in (1, 2):
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{k}{j}'); os.makedirs(d, exist_ok=True)
        json.dump(dict(size=[832, 1472], style=ST, ref_style=ST, refs={}, shots=[dict(id=f'{k}{j}-{s}', seed=s, prompt=p) for s in ((11, 12, 13) if j == 1 else (24, 25, 26))]), open(d + '/shots.json', 'w'), indent=1)
