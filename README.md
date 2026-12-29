# Tiny Coach site

Landing page and privacy policy for Tiny Coach, served by GitHub Pages at https://tinycoach.zhangshifeng.dev/.

- `/ja/`, `/en/`, `/zh-hans/`: the landing page in each language
- `/`: the Japanese page (canonical `/ja/`). It is the support and marketing URL registered in App Store Connect, so it must keep showing the support contact. Old `?lang=en|zh` links go to the matching page.
- `/privacy/`: privacy policy, linked from the app's paywall. Keep this address.

## Editing

The landing pages and `sitemap.xml` are generated. Edit `tools/copy_text.py` (copy) or `tools/build.py` (markup), then run:

```sh
python3 tools/build.py
```

`tools/courses.json` is exported from the app's course catalog. Update `UPDATED` in `tools/build.py` when the content changes.

## Adding a guide article

`/ja/guide/` stays offline until there is an article.

1. Copy `tools/templates/ja/guide/article.html.tmpl` to `ja/guide/<slug>/index.html` and fill in every `{{…}}`. Use `guide_<topic>` as the App Store `ct` value.
2. For the first article, also copy `index.html.tmpl` to `ja/guide/index.html`, and link to it from the Japanese landing page.
3. Add the new addresses to the sitemap in `tools/build.py`.
