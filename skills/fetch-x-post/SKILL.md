---
name: fetch-x-post
description: Fetch and read X (Twitter) post content, author info, engagement metrics, media, and quoted posts from x.com or twitter.com status URLs without JavaScript or login. Use whenever the user shares an X/Twitter link (x.com, twitter.com, fxtwitter.com, fixupx.com, vxtwitter.com) or asks to read, summarize, translate, or fact-check a tweet or X post.
allowed-tools: execute_bash
---
# fetch-x-post

Fetch full X (Twitter) post content as structured JSON using the public FxTwitter API (`api.fxtwitter.com`), with X's official oEmbed endpoint (`publish.x.com/oembed`) as a fallback.

## When to Use

- The user shares an `x.com` or `twitter.com` status URL (including `fxtwitter.com`, `fixupx.com`, or `vxtwitter.com` links) and asks to read, summarize, translate, or verify its content.
- Standard `google:browse` or browser navigation on `x.com` is blocked by HTTP 403, login walls, or JavaScript rendering requirements.

## Steps

1. Ensure outbound internet access is enabled in the sandbox VM. If `execute_bash` fails due to disabled network access, call `request_internet_access` first.
2. Run the bundled script `scripts/fetch_x_post.py` with the target X status URL:

   ```bash
   python3 scripts/fetch_x_post.py "https://x.com/<user>/status/<id>"
   ```

3. Parse the returned JSON output:
   - `text`: Full untruncated post text.
   - `author_name` and `author_handle`: Display name and `@handle`.
   - `created_at`: Publication timestamp.
   - `replies`, `retweets`, `likes`, `views`: Engagement counts.
   - `media`: Lists of `photos` and `videos` URLs if attached.
   - `quoted_post`: Quoted post details if present.
   - If `source` is `oembed_fallback`, extract the text from the `html` field (note that long posts may be truncated in oEmbed).

4. Present the post content clearly to the user, and fact-check or analyze claims if requested.

## Gotchas

- Always include the required `Google-Agent` `User-Agent` header when making HTTP requests from `execute_bash` (handled automatically by `scripts/fetch_x_post.py`).
- Private (protected), deleted, or suspended accounts/posts cannot be fetched because public embed APIs only return publicly visible posts.
- Query parameters like `?s=46` or tracking tokens do not affect fetching; the script extracts `<user>` and `<id>` directly from the URL path.
