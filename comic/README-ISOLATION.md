# comic/ is film TWO. Read this before `npm install`.

This project renders the comic bench course. `../film` renders the 47:36
industrial cut, which Robert has asked to be left rebuildable.

## What is isolated

Completely. Separate `src/`, separate `specs.js`, separate
`public/audio/`, separate build script (`hardware/build_comic.py`),
separate output (`hardware/video/comic/`). Verified 2026-12-11: nothing
under `../film` was modified while this project was created.

## What is NOT isolated

`node_modules` **is a directory junction into `../film/node_modules`.**
It was made that way to avoid a second multi-hundred-megabyte install of
an identical dependency tree.

That is safe only while both projects want exactly the same packages.
It stops being safe the moment film two needs a package film one does
not, because:

* `npm install <anything>` run here writes into **film one's** tree, and
* a floating range would let that install bump the Remotion film one
  renders with.

Mitigation in place: every dependency in this `package.json` is pinned
to an **exact** version, no `^`, so an install cannot float the shared
tree out from under film one.

## If film two needs its own package

Do this first, in order:

    rmdir comic\node_modules          # removes the junction, NOT the target
    cd comic && npm install           # a real tree of its own

`rmdir` on a junction deletes the link only. Do **not** use
`rm -rf comic/node_modules` from a POSIX shell without checking that it
follows the link — that would delete film one's dependencies.
