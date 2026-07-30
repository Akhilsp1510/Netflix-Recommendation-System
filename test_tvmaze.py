import urllib.request, json
def get_bg(title):
    try:
        res = urllib.request.urlopen(f'http://api.tvmaze.com/singlesearch/shows?q={title.replace(" ", "%20")}&embed=images')
        data = json.loads(res.read())
        bgs = [img['resolutions']['original']['url'] for img in data['_embedded']['images'] if img['type'] == 'background']
        return bgs[0] if bgs else None
    except Exception as e:
        return str(e)

print('Dark:', get_bg('Dark'))
print('Peaky Blinders:', get_bg('Peaky Blinders'))
