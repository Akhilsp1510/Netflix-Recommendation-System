import urllib.request, re

def get_backdrop(query):
    try:
        req = urllib.request.Request(f'https://www.themoviedb.org/search?query={query}', headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        # Find the link to the show/movie
        m = re.search(r'href="(/tv/\d+|/movie/\d+)[^"]*"', html)
        if m:
            url = m.group(1)
            req2 = urllib.request.Request(f'https://www.themoviedb.org{url}', headers={'User-Agent': 'Mozilla/5.0'})
            html2 = urllib.request.urlopen(req2).read().decode('utf-8')
            # Extract backdrop
            m2 = re.search(r'https://media\.themoviedb\.org/t/p/w1920_and_h800_multi_faces([^"\'\s]+)', html2)
            if m2:
                return f"https://image.tmdb.org/t/p/original{m2.group(1)}"
            else:
                return "Backdrop not found"
        return "Show not found"
    except Exception as e:
        return str(e)

print("Stranger Things:", get_backdrop("Stranger+Things"))
print("Dark:", get_backdrop("Dark"))
print("Peaky Blinders:", get_backdrop("Peaky+Blinders"))
print("The Matrix:", get_backdrop("The+Matrix"))
