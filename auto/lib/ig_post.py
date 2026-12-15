"""Post approved reels to Instagram when their time comes, with Instagram's official API
(Instagram API with Instagram Login). Runs in GitHub Actions every 20 minutes.

Secrets: IG_TOKEN (long-lived Instagram user token); IG_USER_ID is optional (read from the token).
Only reels whose status.json says approved: true and whose instagram.post_at has passed are posted.
"""
import datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'config.json')))
API = CFG['instagram_api']


def call(method, path, params, token):
    params = dict(params, access_token=token)
    data = urllib.parse.urlencode(params).encode()
    url = f'{API}/{path}'
    req = urllib.request.Request(url, data=data if method == 'POST' else None, method=method)
    if method == 'GET':
        req = urllib.request.Request(url + '?' + data.decode())
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf8', 'replace')
        raise RuntimeError(f'{path}: HTTP {e.code} {body[:300]}'.replace(token, '***'))


def reachable(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


def post_one(rid, st, spec, token, user):
    video = st['video_url'] if reachable(st['video_url']) else st['raw_video_url']
    cover = st['cover_url'] if reachable(st['cover_url']) else st['raw_cover_url']
    ig = spec.get('post', {}).get('instagram', {})
    params = {'media_type': 'REELS', 'video_url': video, 'caption': ig.get('caption', ''),
              'share_to_feed': 'true', 'cover_url': cover}
    if ig.get('trial'):
        params['trial_params'] = json.dumps({'graduation_strategy': ig['trial']})
    c = call('POST', f'{user}/media', params, token)
    cid = c['id']; print(rid, 'container', cid, flush=True)
    for _ in range(40):                                  # up to ~10 minutes of processing
        time.sleep(15)
        s = call('GET', cid, {'fields': 'status_code,status'}, token)
        code = s.get('status_code')
        if code == 'FINISHED':
            break
        if code in ('ERROR', 'EXPIRED'):
            raise RuntimeError(f'Instagram could not process the video: {s.get("status")}')
    else:
        raise RuntimeError('Instagram was still processing the video after 10 minutes')
    pub = call('POST', f'{user}/media_publish', {'creation_id': cid}, token)
    mid = pub['id']
    info = call('GET', mid, {'fields': 'permalink,media_product_type'}, token)
    return mid, info.get('permalink')


def main():
    token, user = os.environ.get('IG_TOKEN'), os.environ.get('IG_USER_ID')
    if not token:
        print('::notice::The IG_TOKEN secret is not set, so nothing is posted to Instagram.')
        return
    print(f'::add-mask::{token}')
    if not user:                                    # the token knows its own account
        user = call('GET', 'me', {'fields': 'user_id,username'}, token)['user_id']
    now = dt.datetime.now(dt.timezone.utc)
    failed = []
    for rid in sorted(os.listdir(os.path.join(ROOT, 'reels'))):
        sp = os.path.join(ROOT, 'reels', rid, 'status.json')
        if not os.path.exists(sp):
            continue
        st = json.load(open(sp)); ig = st.get('instagram', {})
        if not st.get('approved') or ig.get('skip') or ig.get('media_id') or not ig.get('post_at'):
            continue
        if dt.datetime.fromisoformat(ig['post_at'].replace('Z', '+00:00')) > now:
            continue
        if ig.get('attempts', 0) >= 3:
            continue
        spec = json.load(open(os.path.join(ROOT, 'reels', rid, 'reel.json'), encoding='utf8'))
        try:
            mid, link = post_one(rid, st, spec, token, user)
            ig.update({'media_id': mid, 'permalink': link, 'posted_at': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')})
            ig.pop('error', None)
            print(rid, 'posted', link, flush=True)
        except Exception as e:
            ig['attempts'] = ig.get('attempts', 0) + 1; ig['error'] = str(e)[:300]
            failed.append(rid); print(f'::error::{rid}: {e}', flush=True)
        st['instagram'] = ig
        json.dump(st, open(sp, 'w'), indent=1)
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
