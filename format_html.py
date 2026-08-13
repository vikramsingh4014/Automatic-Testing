import bs4
with open('cart_html_dump.html', 'r', encoding='utf-8') as f:
    soup = bs4.BeautifulSoup(f.read(), 'html.parser')

with open('cart_html_pretty.html', 'w', encoding='utf-8') as f:
    f.write(soup.prettify())
