# 05_OUTPUT. Everything Ledge builds

Every file Ledge makes for an application lands here and nowhere else. Nothing here is sent by
itself: a file leaves only when the HANDS stage attaches it to an ATS form (or the owner sends it).

## Folders

```
05_OUTPUT/
  tailored/                      the record: every CV and letter ever built, one per posting
    <Owner>_CV_<SLUG>_v1.pdf     a build. A rebuild after a fix is _v2, _v3. Never overwritten.
    <Owner>_Cover_Letter_<SLUG>_v1.pdf
    send_<SLUG>/                 what actually goes out for that application
      <Owner>_CV_<SLUG>.pdf
      <Owner>_Cover_Letter_<SLUG>.pdf
  dossiers/<slug>/               interview prep, built by COACH on an interview invitation
    dossier.json                 the content (install/DOSSIER-SCHEMA.md)
    dossier.html, dossier.pdf    rendered by python3 02_ENGINE/dossier.py <slug>
```

- `<Owner>` is the owner's name as it should appear to an employer, from `owner.name` in
  `00_ME/ledge.config.json`, with spaces as underscores (EXAMPLE: `Jane_Doe_CV_Example_GmbH.pdf`).
- `<SLUG>` is the company (and role, when there are two at one company) with spaces as
  underscores, for example `Example_GmbH` or `Example_GmbH_Analyst`.

## No version numbers on uploads

An employer must never see `_v3` in a file name. So:

1. The `_vN` builds stay in `tailored/` as the record of what was built and why it changed.
2. What goes out is a **byte-identical copy** of the newest `_vN`, made with a plain copy (not a
   link), in `tailored/send_<SLUG>/`, with the version number dropped from the name.
3. Before uploading, check that the sha256 of the send copy matches the newest `_vN`.
4. After uploading, read the file names back from the form to be sure the right files are attached.

## Rules

- **Only built files.** Every CV here was built by the engine from verified facts and passed every
  gate (`cv_gate`, `source_check`, the country norms for the posting's country, the HR panel
  score). A file that failed a gate is not copied into `send_<SLUG>/`.
- **Nothing is deleted.** A file that is no longer wanted moves to `_to_delete/` with a manifest;
  the owner empties that folder.
- **Private.** This folder holds the owner's CVs and letters. It is never shared, synced to a
  public place, or put into a zip of the kit.
- **The system name never appears on a CV, letter, email or form.** Documents carry the owner's
  name only.
