# Серия 1. «Четвёртая»

**Хронометраж:** 44 секунды, 12 кадров, 9:16. **Озвучка:** английская. **Субтитры:** русские, файл `episode-01-ru.srt`.

**Суть:** Сора надевает старинное кимоно на съёмке в Токио и попадает в Эдо 1657 года. Незнакомый художник прячет её от стражи, потому что уже рисовал её лицо.

## Сценарий

| № | Время | Кадр | Голос | Реплика (EN) | Субтитр (RU) | Звук |
|---|---|---|---|---|---|---|
| 1 | 0:00-0:03 | Тлеющее кимоно | Сора (за кадром), тихо, почти шёпотом | Three girls wore this kimono. All three died. | Три девушки носили это кимоно. Все три умерли. | Тишина, треск углей, один низкий удар |
| 2 | 0:03-0:07 | Съёмка в Токио, 2027 | Фотограф (за кадром) / Сора, он спокойно, она растерянно | Beautiful. Don't move. / Why is it warm? | Прекрасно. Не двигайся. / Почему оно тёплое? | Щелчки камеры, гул студии |
| 3 | 0:07-0:10 | Вспышка | Сора (за кадром), ровно, с паузой перед fourth | I was the fourth. | Я стала четвёртой. | Звук втягивается внутрь, затем полная тишина |
| 4 | 0:10-0:14 | Эдо, 1657 | Сора, нервный смешок | Guys? Is this the set? | Ребята? Это декорации? | Ветер, далёкий деревянный колокол |
| 5 | 0:14-0:17 | Стража | Стражник, резкий крик | You! Show your face! | Эй! Покажи лицо! | Шаги по снегу, барабан тайко |
| 6 | 0:17-0:20 | Рука из темноты | Сатоши, шёпот | Not a sound. | Ни звука. | Рывок ткани, музыка обрывается |
| 7 | 0:20-0:25 | Укрытие | Сатоши, шёпотом, без эмоций | A foreigner found here dies. So does whoever hides her. | Чужестранку здесь ждёт смерть. И того, кто её спрячет. | Шаги за стеной, два сердцебиения |
| 8 | 0:25-0:28 | Вопрос Соры | Сора, шёпот, голос дрожит | Then why are you hiding me? | Тогда почему ты меня прячешь? | Шаги удаляются |
| 9 | 0:28-0:32 | Ответ | Сатоши, тихо, после паузы в секунду | Because I know your face. | Потому что я знаю твоё лицо. | Одна нота кото |
| 10 | 0:32-0:37 | Рисунок | Сора, на выдохе | That's me. When did you draw this? | Это я. Когда ты это нарисовал? | Шорох бумаги, кото повторяет ноту |
| 11 | 0:37-0:40 | «Вчера» | Сатоши, очень тихо | Yesterday. | Вчера. | Музыка останавливается |
| 12 | 0:40-0:44 | Город в огне | без слов | - | - | Гул пожара нарастает и резко обрывается |

**Текст на экране (добавить при монтаже, не генерировать):**

- Кадр 2: `TOKYO, 2027`
- Кадр 4: `EDO, 1657`, через секунду `29 DAYS UNTIL THE FIRE` / «До огня осталось 29 дней»
- После кадра 12: чёрный экран, полсекунды тишины, конец без титров.

## Порядок работы

1. Подготовьте листы персонажей: Сора в кимоно (промпты 9 и 10) и Сатоши (промпты 2 и 10).
2. Сгенерируйте рисунок Сатоши, он нужен в кадрах 10 и 12.
3. Сделайте 12 ключевых кадров в Nano Banana 3, прикрепляя указанные референсы в том же порядке.
4. Оживите каждый кадр промптом движения в видеогенераторе (изображение в видео). Если минимальная длина клипа 5 секунд, обрежьте лишнее.
5. Озвучьте реплики отдельно, затем наложите звук и субтитры. В кадрах 2 и 4-11 герои говорят на экране или рядом: там, где видны губы, нужен липсинк.

## Реквизит: рисунок Сатоши

Референс: Сора в кимоно.

```text
A black ink brush portrait on aged cream-coloured handmade paper, painted in the 17th century Japanese style with confident brush lines and soft grey washes. Image 1 shows the woman to portray: keep her recognisable face, blunt fringe, jade hairpin with one pearl, and kimono with waves and chrysanthemums. She looks over her shoulder. Behind her, a wooden city with a tall castle keep is burning, painted in loose dark strokes. Black ink only, no colour, vertical 9:16, no writing, no seals, no watermark.
```

## Промпты по кадрам

### Кадр 1. Тлеющее кимоно (3 с)

Референсы по порядку: Сора в кимоно.

Изображение:

```text
Image 1 is Sora in the violet kimono: keep her face, hair, jade hairpin and kimono exactly the same. Extreme close-up of the hem of the violet silk kimono in darkness. A thin line of glowing orange embers crawls through the silver wave pattern without burning it. Shallow depth of field. The only light comes from the embers. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
Embers slowly travel along the silk threads, tiny sparks rise. Slow push-in, 3 seconds.
```

### Кадр 2. Съёмка в Токио, 2027 (4 с)

Референсы по порядку: Сора в кимоно.

Изображение:

```text
Image 1 is Sora in the violet kimono: keep her face, hair, jade hairpin and kimono exactly the same. Sora poses in a modern Tokyo photo studio, three-quarter shot, violet sleeves spread like wings, cold confident model gaze. Black glossy floor with her reflection, large white softbox on the left, blurred silhouettes of the crew and cameras in the foreground. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
She slowly turns her head to the camera, sleeves drift. Two camera flashes. Her confidence flickers into unease as she looks down at her sleeve. Slow orbit to the right, 4 seconds.
```

### Кадр 3. Вспышка (3 с)

Референсы по порядку: Сора в кимоно.

Изображение:

```text
Image 1 is Sora in the violet kimono: keep her face, hair, jade hairpin and kimono exactly the same. Dramatic low-angle medium shot of Sora in the dark studio as the kimono hem bursts into swirling golden embers. Long sleeves and hair lift upward as if underwater, her eyes wide with shock. Golden light from below illuminates her face. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
The embers spiral up around her, sleeves and hair float upward, the studio dissolves into white light. Fast push-in to her eyes ending in full white, 3 seconds.
```

### Кадр 4. Эдо, 1657 (4 с)

Референсы по порядку: Сора в кимоно.

Изображение:

```text
Image 1 is Sora in the violet kimono: keep her face, hair, jade hairpin and kimono exactly the same. Wide shot of a narrow wooden street in Edo in the winter of 1657 at night, light snow falling. Sora sits small and alone in the middle of the street in the violet kimono. Low wooden houses with dark lattice windows on both sides, and a tall white castle keep on the horizon under the moon. Cold blue moonlight, one warm paper lantern far away. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
Snow falls, her breath is visible, she slowly raises her head and looks around. Slow crane up revealing the castle, 4 seconds.
```

### Кадр 5. Стража (3 с)

Референсы по порядку: Сора в кимоно + кадр 4 как место.

Изображение:

```text
Image 1 is Sora in the violet kimono: keep her face, hair, jade hairpin and kimono exactly the same. Image 2 is the location: keep the same street and snow. Over-the-shoulder shot from behind Sora: two Edo night guards in dark clothes and straw hats, faces in shadow, walk toward her raising round paper lanterns and long wooden staffs. Warm lantern light cuts through the blue night. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
The guards stride forward, lanterns swing, Sora steps back. Slight handheld shake, 3 seconds.
```

### Кадр 6. Рука из темноты (3 с)

Референсы по порядку: Сора + Сатоши.

Изображение:

```text
Image 1 is Sora in the violet kimono, image 2 is Satoshi: keep both faces, hairstyles and outfits exactly the same. Medium shot at the mouth of a dark alley. Satoshi reaches out from the shadow and pulls Sora by her wrist out of the lantern light, her violet sleeve sweeping through the falling snow. Her face is startled, his is focused. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
He pulls her quickly into the dark alley, her sleeve trails behind and vanishes a moment before the lantern light arrives. Fast whip pan, 3 seconds.
```

### Кадр 7. Укрытие (5 с)

Референсы по порядку: Сора + Сатоши.

Изображение:

```text
Image 1 is Sora in the violet kimono, image 2 is Satoshi: keep both faces, hairstyles and outfits exactly the same. Close two-shot inside a cramped wooden storehouse. Sora and Satoshi stand side by side with their backs against the wall, holding their breath. Thin stripes of warm lantern light pass through the wooden slats across their faces. He watches the door, she watches him. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
Stripes of light slide across their faces as the guards walk past outside. He speaks in a whisper without turning his head, she turns to him. Very slow push-in, 5 seconds.
```

### Кадр 8. Вопрос Соры (3 с)

Референсы по порядку: Сора в кимоно.

Изображение:

```text
Image 1 is Sora in the violet kimono: keep her face, hair, jade hairpin and kimono exactly the same. Tight close-up of Sora in a dark wooden storehouse, a single stripe of warm light across her glossy tearful eyes, one snowflake melting on her cheek. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
The light stripe slowly fades from her face, she whispers the question, her lips tremble slightly. Static camera, 3 seconds.
```

### Кадр 9. Ответ (4 с)

Референсы по порядку: Сатоши.

Изображение:

```text
Image 1 is Satoshi: keep his face, hair, mole under the left eye and indigo clothes exactly the same. Tight close-up of Satoshi in a dark wooden storehouse, half of his face in shadow, cold moonlight on the other half, his amber eyes looking directly at Sora just off camera with disbelief and quiet awe. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
He finally turns his head toward her, hesitates, then speaks softly. Slow push-in, 4 seconds.
```

### Кадр 10. Рисунок (5 с)

Референсы по порядку: Сора + Сатоши + рисунок.

Изображение:

```text
Image 1 is Sora in the violet kimono, image 2 is Satoshi: keep both faces, hairstyles and outfits exactly the same. Image 3 is the ink drawing. Satoshi's tiny room lit by one oil lamp on the left, brushes and papers on the floor. He kneels and unrolls a paper scroll with the ink portrait from image 3 facing the camera. Sora kneels beside him, her hand over her mouth. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
He unrolls the scroll, the portrait is gradually revealed, Sora leans closer and freezes. The lamp flame flickers. Slow push-in toward the drawing, 5 seconds.
```

### Кадр 11. «Вчера» (3 с)

Референсы по порядку: Сатоши.

Изображение:

```text
Image 1 is Satoshi: keep his face, hair, mole under the left eye and indigo clothes exactly the same. Close-up of Satoshi lit by a single warm oil lamp from the left, dark room behind him. He looks up from the paper, frightened by his own answer. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
He slowly raises his eyes to the camera and says one word. The lamp flame trembles. Static camera, 3 seconds.
```

### Кадр 12. Город в огне (4 с)

Референсы по порядку: рисунок.

Изображение:

```text
Image 1 is the ink drawing: keep the portrait and brushwork exactly the same. Extreme close-up of the upper part of the paper, where a burning city with a tall castle keep is painted in black ink behind the woman's portrait. A few ink flames begin to glow real orange. Warm lamp light from the left. Style: high-end 3D character render, realistic adult body proportions, slightly stylized faces with expressive eyes, glossy luminous skin with crisp highlights, rich fabric texture, dramatic cinematic mood. Vertical 9:16, no text, no logos, no watermark.
```

Движение:

```text
The camera glides from the painted face to the burning city behind her. The ink flames start to move and glow orange, paper edges darken. Ends in sudden black, 4 seconds.
```

## Подпись к посту

```text
Three girls wore this kimono. She is the fourth.
29 days until the fire. Episode 1 of 30.
New episode every day.
```

При публикации включите отметку о контенте, созданном с помощью ИИ.
