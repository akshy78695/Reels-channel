#!/usr/bin/env bash
# Pick the Gemini key for this run without ever printing it. Uses the paid key (GEMINI_API_KEY_PAID) unless one tiny
# request says its prepaid credit is used up (HTTP 402) or the key is refused (401/403); then the free key
# (GEMINI_API_KEY). The chosen key goes to GITHUB_ENV, masked, so later steps read it as GEMINI_API_KEY.
set -u
pick=""; which=""
try() {  # $1 key -> prints HTTP code
  curl -s -o /tmp/gk.json -w '%{http_code}' -H "x-goog-api-key: $1" -H 'Content-Type: application/json' \
    -d '{"contents":[{"parts":[{"text":"ok"}]}]}' \
    https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent
}
if [ -n "${PAID:-}" ]; then
  code=$(try "$PAID"); echo "paid key: HTTP $code"
  case "$code" in 401|402|403) echo "paid key can't be used now ($(python3 -c "import json;print(json.load(open('/tmp/gk.json')).get('error',{}).get('status',''))" 2>/dev/null)), trying the free key";;
    *) pick="$PAID"; which=paid;; esac
fi
if [ -z "$pick" ] && [ -n "${FREE:-}" ]; then pick="$FREE"; which=free; fi
if [ -z "$pick" ]; then echo "no usable Gemini key"; exit 0; fi
echo "::add-mask::$pick"
{ echo "GEMINI_API_KEY=$pick"; echo "GEMINI_KEY_USED=$which"; } >> "$GITHUB_ENV"
echo "using the $which key"
