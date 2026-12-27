# Publishing a ClearCut Studio release

ClearCut Studio releases are created from version tags. The GitHub Actions workflow
`.github/workflows/release.yml` builds the Windows and Linux desktop bundles,
builds the Python wheel and source distribution, and attaches those files to a
GitHub Release with generated release notes.

## Create a release

1. Ensure the development branch has passed CI and has been merged into the
   release branch only after review.
2. Confirm that `APP_VERSION` in `clearcut/config.py`,
   `__version__` in `clearcut/__init__.py`, and `version` in
   `pyproject.toml` agree.
3. From a local clone of the approved release commit, create and push the tag:

   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```

   Replace `1.0.0` with the version being released.
4. Open the repository's Actions tab and monitor the **Release** workflow.
5. When both platform builds and package builds succeed, review the generated
   GitHub Release and its attached assets before announcing it.

## Published assets

Each successful tagged release is intended to include:

- Windows desktop application bundle (`.zip`)
- Linux desktop application bundle (`.zip`)
- Python wheel (`.whl`)
- Python source distribution (`.tar.gz`)
- Automatically generated release notes

The Python wheel and source distribution are attached to the GitHub Release.
They are not automatically published to PyPI by this workflow. Publishing to
PyPI requires a project on PyPI and a configured trusted publisher for this
repository. GitHub Packages does not provide a general-purpose Python package
registry, so the GitHub Release assets are the repository's current download
channel.

## Release safety

Do not tag an unreviewed draft PR. Verify the CI matrix, test the packaged
application on clean Windows and Linux machines, and review the release assets
before describing the build as production-ready.
