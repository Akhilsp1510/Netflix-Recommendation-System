import urllib.request, re
def get_tmdb(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    html = urllib.request.urlopen(req).read().decode('utf-8')
    m = re.search(r'property="og:image" content="([^"]+)"', html)
    if m:
        # og:image might be a poster, but let's check for backdrops.
        # Let's search for w1920_and_h800_multi_faces
        m2 = re.search(r'https://media\.themoviedb\.org/t/p/w1920_and_h800_multi_faces([^"\'\s]+)', html)
        if m2:
            return "https://image.tmdb.org/t/p/original" + m2.group(1)
        else:
            return m.group(1).replace("w500", "original") # fallback
    return None

print('Stranger Things:', get_tmdb('https://www.themoviedb.org/tv/66732-stranger-things'))
print('Dark:', get_tmdb('https://www.themoviedb.org/tv/70523-dark'))
print('Peaky Blinders:', get_tmdb('https://www.themoviedb.org/tv/60574-peaky-blinders'))
