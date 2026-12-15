"""Keep the Instagram token alive (long-lived tokens last 60 days; refreshing gives 60 more).

Writes the refreshed token to the file given as argv[1] (never printed). The workflow then saves it
back to the IG_TOKEN secret when a GH_PAT secret is present.
"""
import json, os, sys, urllib.parse, urllib.request

tok = os.environ.get('IG_TOKEN')
if not tok:
    print('::notice::IG_TOKEN is not set, nothing to refresh.'); sys.exit(0)
print(f'::add-mask::{tok}')
q = urllib.parse.urlencode({'grant_type': 'ig_refresh_token', 'access_token': tok})
try:
    with urllib.request.urlopen('https://graph.instagram.com/refresh_access_token?' + q, timeout=60) as r:
        res = json.loads(r.read())
except urllib.error.HTTPError as e:
    print('::error::Instagram token refresh failed: ' + e.read().decode('utf8', 'replace')[:300].replace(tok, '***'))
    sys.exit(1)
new = res['access_token']
print(f'::add-mask::{new}')
days = int(res.get('expires_in', 0)) // 86400
open(sys.argv[1], 'w').write(new)
print(f'token refreshed, valid for {days} more days; same token: {new == tok}')
