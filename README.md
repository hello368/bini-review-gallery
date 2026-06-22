# Bini Review Gallery

GitHub Pages review workflow for Bini Body LoRA images.

## Folders

- `generated/bini_body_lora/` - generated RunPod/ComfyUI images and matching caption `.txt` files
- `contact_sheets/bini_body_lora/` - contact sheet SVG files
- `reviews/` - review notes pasted from ChatGPT
- `selected/bini_body_lora/` - usable images copied from `generated`
- `rejected/bini_body_lora/` - rejected images copied from `generated`

## Commands

```bash
python make_contact_sheet.py
python build_gallery.py
git add .
git commit -m "update Bini review gallery"
git push
```

## Revision Loop

1. RunPod generates images.
2. Copy images and captions into `generated/bini_body_lora/`.
3. Run `python make_contact_sheet.py`.
4. Run `python build_gallery.py`.
5. Commit and push.
6. Review the public GitHub Pages link.
7. Paste ChatGPT review results into `reviews/review_notes.md`.
8. Move usable images to `selected/bini_body_lora/`.
9. Move rejected images to `rejected/bini_body_lora/`.
10. Run the next revision cycle.

## GitHub Pages

Publish this repository from the `main` branch root in GitHub Pages settings. The gallery entry point is `index.html`.
