# Encrypted static page

`index.html` asks for a password and decrypts `shebbak.bin` in the browser. Nothing readable is stored here.

| File | What it is |
| --- | --- |
| `shebbak.bin` | The page: salt(16) + iv(12) + AES-256-GCM, key from PBKDF2-SHA256, 600,000 rounds, lowercased password |
| `album.cfg` | Encrypted GitHub token for the private `album` repository |
| `tools/source.enc` | Encrypted editable source, same scheme |
| `tools/restore.py` | Decrypts the source, or exports the shared album |

## Edit the page

1. `python3 tools/restore.py source work`
2. Edit `work/index.html` (page) or `work/alb/` (shared album).
3. Put the password in `work/pw.txt`, run `python3 build.py` inside `work`, then delete `pw.txt`.
4. Copy the contents of `work/gh/` to the root of this repository and push to `main`.
5. Refresh `tools/source.enc` too, or the next edit starts from an old copy: `python3 pack.py PATH_TO_THIS_REPO` inside `work`, before deleting `pw.txt`.

Never commit `work`, the password or a token.

## Renew the album token (about once a year)

Make a fine-grained token limited to the `album` repository with Contents: Read and write.
Open the site with `#setup` at the end of the address, paste the token, and save the code it shows as `album.cfg`.

## Move to another host or domain

The files are plain static files, so any static host works. The album keeps using the private `album` repository.
For a custom domain, set it in this repository's Settings, Pages. `robots` tags keep the page out of search.
