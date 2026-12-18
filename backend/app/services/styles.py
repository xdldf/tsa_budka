from app.models import Style


def style(
    id: str,
    name: str,
    description: str,
    color: str,
    prompt: str,
    *,
    strips: bool = True,
    category: str = "theme",
    backgrounds: list[str] | None = None,
    outfits: dict[str, list[str]] | None = None,
    merch: str | None = None,
    reference: str | None = None,
    preview: str | None = None,
) -> Style:
    return Style(
        id=id,
        name=name,
        description=description,
        preview_color=color,
        category=category,
        prompt_template=prompt,
        background_images=backgrounds or [],
        outfit_images=outfits or {},
        merch_image=merch,
        style_reference_image=reference,
        preview_image=preview or f"preview_{id}.png",
        supports_double_strip=strips,
    )


STYLES: list[Style] = [
    style("original", "Без обработки", "Оригинальное фото с камеры", "#7d9bb4", "", strips=False).model_copy(update={"category": "original", "preview_image": None}),
    style("retro", "Джазз", "Вечер 1920-х в духе Великого Гэтсби", "#b99248", "Dress every posing participant in elegant, age-appropriate 1920s evening attire inspired by The Great Gatsby (2013). Use Reference Image 2 as the ballroom background.", backgrounds=["retro-gatsby.jpg"], preview="preview_retro.jpg"),
    style("costume-male-summer", "Якутский костюм · мужской летний", "Традиционный летний образ", "#b98342", "Use only the clothing from the outfit reference. Dress every foreground person in this authentic Sakha men's summer costume in a neutral natural setting, not the Lena Pillars.", category="culture", backgrounds=[], outfits={"male": ["yakut_male_no_hat.jpg"]}, preview="preview_costume-male-summer.png"),
    style("costume-male-winter", "Якутский костюм · мужской зимний", "Тёплый северный образ", "#6ba6d6", "Use only the clothing from the outfit reference. Dress every foreground person in this warm authentic Sakha men's winter costume in a neutral winter Yakutian setting, not the Lena Pillars.", category="culture", backgrounds=[], outfits={"male": ["yakut_male_winter.jpg"]}),
    style("costume-male-north", "Костюм коренных народов · мужской", "Суровый северный образ", "#506986", "Use only the clothing from the northern male outfit reference. Reproduce its fur-trimmed traditional northern costume, beadwork, long-hair details, boots and red leg coverings exactly. Create an authentic ceremonial northern Sakha men's portrait in a neutral northern setting, not the Lena Pillars.", category="culture", backgrounds=[], outfits={"male": ["yakut_north_male.jpg"]}),
    style("costume-male-botur", "Якутский костюм · Ботур", "Образ якутского богатыря", "#a65c39", "Use the Botur warrior outfit reference as the exact foundation. Reproduce the helmet, layered dark armor, shoulder guards, segmented chest and skirt armor, belt, olive undergarment and sword exactly as shown. Preserve exact identity, pose and anatomy in a neutral natural setting; make it heroic, realistic and respectful.", category="culture", backgrounds=[], outfits={"male": ["yakut_botur.jpg"]}),
    style("costume-female-summer", "Платье халадай", "Лёгкий традиционный образ", "#e08fa8", "Use only the clothing from the outfit reference. Dress every foreground person in this authentic Sakha women's summer costume in a neutral natural setting, not the Lena Pillars.", category="culture", backgrounds=[], outfits={"female": ["yakut_female_1.jpg"]}),
    style("costume-female-winter", "Якутский костюм · женский зимний", "Тёплый зимний образ", "#b9d8ec", "Use both views of the supplied Sakha women's winter costume as a clothing reference. Reproduce the long dark coat with fur trim, tall pointed embroidered hat, patterned beadwork, layered ornaments and red skirt hem. Tailor the outfit to each participant's own proportions in a neutral winter setting. Use the reference solely for the outfit and its accessories.", category="culture", backgrounds=[], outfits={"female": ["yakut_winter_female_ca2026.jpg"]}),
    style("costume-female-north", "Костюм коренных народов · женский", "Северная церемония", "#7b93b1", "Use only the clothing from the northern female outfit reference. Reproduce its brown fur-trimmed coat, colorful beadwork, headwear, white fur cuffs and traditional boots exactly. Create an authentic ceremonial northern Sakha women's portrait in a calm neutral northern setting, not the Lena Pillars.", category="culture", backgrounds=[], outfits={"female": ["yakut_north_female.jpg"]}),
    style("costume-female-jewelry", "Якутские украшения", "Традиционные серебряные украшения", "#c7c9d6", "Add only the authentic Sakha silver jewelry from the reference: the forehead ornament, long side earrings, chest necklace and layered silver pendants. Keep the person's original clothing, hair, body, pose, background and every other detail unchanged. Do not add a costume, fur, hat or new clothing.", category="culture", backgrounds=[], outfits={"female": ["yakut_jewelry.jpg"]}),
    style("lena-pillars-winter", "Ленские столбы · зима", "Зимняя Якутия", "#8cb8db", "The location is the Lena Pillars in winter Yakutia. Dress every posing participant in an ordinary realistic warm winter jacket with no logos or branded merchandise. Preserve the person's original identity and natural pose.", category="travel", backgrounds=["yakutia-lenskie-stolby.jpg"]),
    style("fashion", "Мода", "Универсальная fashion-съёмка", "#d99b8f", "Use the fashion reference as the strict visual target: avant-garde editorial fashion, mirrored geometric surfaces, sharp sculptural silhouettes, reflective silver materials, dramatic soft-gold studio light and premium magazine composition. Create an inclusive editorial look that works naturally for any person: adapt the couture silhouette, garment cut, styling and accessories to the person's own presentation without feminizing, masculinizing or changing their identity. Prefer strong unisex tailoring and sculptural outerwear when gendered styling is not clearly appropriate. Add clearly Yakut/Sakha visual motifs to the garment and accessories: authentic geometric ornament patterns, restrained silver details and northern-inspired structure, while keeping the futuristic mirrored couture aesthetic. Preserve exact identity, natural face, hairstyle, body and anatomy. No text, logos or watermarks.", reference="fashion-yakut.png"),
    style("frozen-face", "Иней", "Морозный арт-эффект", "#9ccfe1", "Create a photorealistic extreme-Yakutian-frost portrait with clearly visible delicate white frost crystals on the eyebrows, hair and especially along both the upper and lower eyelashes of both eyes. The eyelashes must look naturally coated with fine sparkling hoarfrost, with individual frosted lashes visible in sharp detail. Keep the eyes open, unobstructed and recognizable; do not alter their shape, color or expression. Add visible breath and cold icy light. Preserve exact identity and keep the face natural."),
    style("anime", "Аниме", "Яркий аниме-портрет", "#ef7ca6", "Use Reference Image 2 as the strict, primary and dominant style target. Reproduce its exact overall art direction as closely as possible: the same polished Japanese fashion-anime illustration finish, line-art thickness and placement, expressive anime eyes, face rendering, hair rendering with warm brown and honey highlights, soft pastel lavender and icy-blue clothing, pink accents, bright star sparkles, cute sticker-like decorations, warm peach outline around the figures, layered character composition and clean printed key-art quality. Reproduce the exact three-part layout of Reference Image 2: (1) a dominant large close-up portrait, (2) a smaller full-body fashion pose, and (3) a tiny full-body chibi near the bottom. All three views are mandatory in the same finished composition. For couples and groups, show the full group in each of the three views, with the same participants in every view. Repeat only the actual posing participants across those three views. Match the reference’s scale hierarchy, layering, placement, and chibi proportions. Do not substitute another anime aesthetic, generic manga style, semi-realistic anime, 3D anime, watercolor, chibi-only, cartoon, or photorealism. The output must look like it belongs to the same illustrated series as Reference Image 2. Preserve every foreground person's exact identity, facial proportions, age, skin tone, expression and recognizable features; stylize the rendering while keeping the person's real face recognizable and unchanged. Keep the same number of source people and do not invent additional identities. Do not add text, logos or watermarks.", strips=False, reference="anime-style.png"),
    style("gta", "GTA", "Игровой постер в духе GTA", "#f2964a", "Match Reference Image 2 as closely as possible in visual treatment: unmistakably illustrated GTA-like loading-screen key art with prominent dark contour lines, angular facial planes, bold hard-edged cel shading, flat painted color regions, sharp highlights and a crisp graphic finish. Make the outlines clearly visible at print size. Use a saturated peach-pink-purple sunset, palm silhouettes, a coastal modern-city atmosphere, dramatic waist-up hero composition and fashionable contemporary clothing. The output must look drawn from edge to edge, never photorealistic and never like a simple photo filter. Keep the mood stylish and cinematic, without violence, guns, logos, game titles or text.", reference="gta-style.png"),
    style("cyberpunk", "Киберпанк", "Неон и технологии", "#8b5cf6", "Create an Arctic cyberpunk portrait at night with frosted neon, holographic interfaces and a futuristic Yakutsk skyline. Dress every participant in unmistakable cyberpunk clothing: futuristic techwear, layered armored jackets, glowing circuit details and high-tech accessories. Preserve exact identity.", preview="preview_cyberpunk_v2.png"),
    style("postcard-soviet", "Открытка в советском стиле", "Новогодняя ретро-открытка", "#cf4f4f", "Use Reference Image 2 as the exact visual style target for a soft hand-painted Soviet New Year postcard: warm textured brushwork, gentle blue winter sky, falling snow, decorated Christmas tree, cozy vintage holiday lighting and nostalgic printed-paper finish. Preserve the people from Reference Image 1 and adapt winter clothing naturally for men or women. Do not include the dog from the style reference or add any animals. Preserve the exact greeting words «С Новым Годом» at the bottom in a large elegant red vintage script, as part of the postcard design. Do not copy watermarks or any other text.", strips=False, reference="soviet-new-year.png"),
    style("postcard-ca", "Новогодняя фотосессия", "Новогодняя фотосессия", "#5f9ea0", "Create a realistic professional New Year portrait using the reference only for its festive composition, snow, Christmas decorations and warm winter lighting. Use natural faces, real skin, fabric and fur textures, believable anatomy and photographic detail. Adapt clothing naturally for a man or woman. Do not use anime, cartoon, chibi, illustration, painting or cel shading. Preserve exact identity and do not add text, logos, watermarks, animals or extra people.", strips=False, reference="new-year-postcard.png"),
]


def get_style(style_id: str) -> Style | None:
    return next((style for style in STYLES if style.id == style_id), None)
