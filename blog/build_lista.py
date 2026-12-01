"""Gera as peças da página de listagem do blog (/blog/, página Elementor 1040) e uma página de teste.

uso: python3 build_lista.py [posts.json]
saídas:
  lista-widget-topo.html     widget HTML do topo: fontes, <style> (lista.css + a parte comum de blog.css) e o cabeçalho
  lista-widget-abre.html     widget HTML com o título da página
  lista-widget-assine.html   widget HTML com o título do formulário de inscrição
  lista-widget-contato.html  widget HTML com a chamada do WhatsApp
  modelo-lista.html          página de teste que imita a marcação do Elementor (só com posts.json)

A parte comum (tokens, página, controles, cabeçalho e rodapé) sai de blog.css, para as duas
páginas não se afastarem. O rodapé é o mesmo widget-pe.html do modelo de post.
"""
import html as html_lib
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).parent
SITE = 'https://dboutmidia.com'
WHATS = 'https://api.whatsapp.com/send?phone=553898461544&amp;text=Ol%C3%A1,%20vim%20pelo%20site%20e%20gostaria%20de%20mais%20informa%C3%A7%C3%B5es.'
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()

# ---- CSS: lista.css com a parte comum de blog.css no lugar do marcador ----
blog = (AQUI / 'blog.css').read_text(encoding='utf-8')
ini = blog.index(':root {')
meio = blog.index('/* ---------- hero: the title on the reading column')
pe_ini = blog.index('/* ---------- footer: letter close')
comum = blog[ini:meio] + blog[pe_ini:]
comum = comum.replace('.single-post', '.page-id-1040').replace('.elementor-location-single', '.elementor-1040')
BOTOES = ('#blog-destaque .elementor-post__read-more', '#blog-assine .elementor-button', '#blog-contato .btn')
comum = re.sub(r'#blog-comentarios \.submit((?::[\w-]+)?)',
               lambda m: ', '.join(b + m.group(1) for b in BOTOES), comum)
lista = (AQUI / 'lista.css').read_text(encoding='utf-8')
assert lista.startswith('/* Hallmark') and '/*@compartilhado@*/' in lista
css = lista.replace('/*@compartilhado@*/', comum.strip())

# ---- widgets ----
topo_post = (AQUI / 'widget-topo.html').read_text(encoding='utf-8')
fontes = topo_post[:topo_post.index('\n<style>')]
barra = topo_post[topo_post.index('</style>\n') + len('</style>\n'):]
barra = barra.replace('href="#blog-corpo"', 'href="#blog-lista"')
barra = barra.replace('class="blog-bar__blog" href', 'class="blog-bar__blog" aria-current="page" href')
assert 'aria-current' in barra and '#blog-lista' in barra
widget_topo = fontes + '\n<style>\n' + css + '</style>\n' + barra
widget_pe = (AQUI / 'widget-pe.html').read_text(encoding='utf-8')

widget_abre = '''<div class="lista-abre">
  <h1>Blog da Dbout Mídia</h1>
  <p>Tráfego pago e captação de pacientes, do mais novo ao mais antigo.</p>
</div>
'''
widget_assine = '''<h2>Inscreva-se em nosso blog</h2>
<p>Acesse, em primeira mão, nossos principais posts diretamente em seu e-mail.</p>
'''
widget_contato = f'''<div class="lista-contato">
  <p>Alcance novos pacientes em 24 horas com a DboutMídia. Junte-se aos empresários de sucesso no nicho da saúde!</p>
  <a class="btn" href="{WHATS}">Quero novos pacientes</a>
</div>
'''
for nome, txt in (('lista-widget-topo.html', widget_topo), ('lista-widget-abre.html', widget_abre),
                  ('lista-widget-assine.html', widget_assine), ('lista-widget-contato.html', widget_contato)):
    assert '—' not in txt and '–' not in txt
    (AQUI / nome).write_text(txt, encoding='utf-8')
print('lista-widget-topo', len(widget_topo))

if len(sys.argv) < 2:
    sys.exit(0)

# ---- página de teste ----
posts = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))


def texto(s):
    return html_lib.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def artigo(p, tag):
    m = (p.get('_embedded', {}).get('wp:featuredmedia') or [{}])[0]
    md = m.get('media_details', {})
    a, mes, d = p['date'][:10].split('-')
    data = '%d de %s de %s' % (int(d), MESES[int(mes) - 1], a)
    tit = html_lib.escape(texto(p['title']['rendered']), quote=False)
    exc = texto(p['excerpt']['rendered']).split()
    # o widget do Elementor corta em 40 palavras o resumo automático dos posts antigos (o CSS limita as linhas)
    exc = html_lib.escape(' '.join(exc if len(exc) <= 40 else exc[:40]), quote=False)
    alt = html_lib.escape(m.get('alt_text', '') or '', quote=True)
    return f'''<article class="elementor-post elementor-grid-item post-{p['id']} post type-post status-publish has-post-thumbnail hentry category-blog">
<a class="elementor-post__thumbnail__link" href="{p['link']}" tabindex="-1"><div class="elementor-post__thumbnail"><img decoding="async" width="{md.get('width', 1200)}" height="{md.get('height', 630)}" src="{m.get('source_url', '')}" class="attachment-full size-full" alt="{alt}"></div></a>
<div class="elementor-post__text">
<{tag} class="elementor-post__title"><a href="{p['link']}">{tit}</a></{tag}>
<div class="elementor-post__meta-data"><span class="elementor-post-date">{data}</span></div>
<div class="elementor-post__excerpt"><p>{exc}</p></div>
<a class="elementor-post__read-more" href="{p['link']}" aria-label="Leia mais sobre {tit}" tabindex="-1">Ler o artigo</a>
</div>
</article>'''


def w(tipo, miolo, extra='', ident=''):
    i = f' id="{ident}"' if ident else ''
    return (f'<div class="elementor-element elementor-widget elementor-widget-{tipo}{extra}"{i}>'
            f'<div class="elementor-widget-container">{miolo}</div></div>')


def con(ident, miolo, tag='div', filho=False):
    cls = 'e-con-full e-con e-child' if filho else 'e-con-boxed e-con e-parent'
    dentro = miolo if filho else f'<div class="e-con-inner">{miolo}</div>'
    return f'<{tag} class="elementor-element e-flex {cls}" id="{ident}">{dentro}</{tag}>'


def grade(arts, skin_extra=''):
    return ('<div class="elementor-posts-container elementor-posts elementor-posts--skin-classic elementor-grid">'
            + ''.join(arts) + '</div>' + skin_extra)


formulario = '''<form class="elementor-form" method="post" name="New Form">
<input type="hidden" name="post_id" value="1040"><input type="hidden" name="form_id" value="b1b33a7">
<input type="hidden" name="referer_title" value="Blog da Dbout Mídia: tráfego pago e captação de pacientes"><input type="hidden" name="queried_id" value="1040">
<div class="elementor-form-fields-wrapper elementor-labels-above">
<div class="elementor-field-type-email elementor-field-group elementor-column elementor-field-group-email elementor-col-100 elementor-field-required">
<label for="form-field-email" class="elementor-field-label">Seu e-mail</label>
<input size="1" type="email" name="form_fields[email]" id="form-field-email" class="elementor-field elementor-size-sm elementor-field-textual" placeholder="nome@clinica.com.br" required="required" autocomplete="email"></div>
<div class="elementor-field-group elementor-column elementor-field-type-submit elementor-col-100 e-form__buttons">
<button class="elementor-button elementor-size-sm" type="submit"><span class="elementor-button-content-wrapper"><span class="elementor-button-text">Enviar</span></span></button></div>
</div></form>'''

destaque = w('posts', grade([artigo(posts[0], 'h2')]), ' elementor-grid-1 elementor-posts--thumbnail-top', 'blog-destaque')
indice = w('posts', grade([artigo(p, 'h2') for p in posts[1:]]), ' elementor-grid-1 elementor-posts--thumbnail-top', 'blog-indice')
pagina = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blog da Dbout Mídia: tráfego pago e captação de pacientes</title>
<meta name="description" content="Artigos da Dbout Mídia sobre tráfego pago, atendimento e captação de pacientes para clínicas odontológicas.">
</head>
<body class="page-template page-template-elementor_canvas page page-id-1040 elementor-default elementor-template-canvas elementor-page elementor-page-1040">
<div data-elementor-type="wp-page" data-elementor-id="1040" class="elementor elementor-1040">
{con('blog-topo', w('html', widget_topo))}
{con('blog-lista', con('blog-abre', w('html', widget_abre) + destaque, 'header', True) + indice, 'main')}
{con('blog-assine', w('html', widget_assine) + w('form', formulario), 'section')}
{con('blog-contato', w('html', widget_contato), 'section')}
{con('blog-pe', w('html', widget_pe), 'footer')}
</div>
</body>
</html>
'''
(AQUI / 'modelo-lista.html').write_text(pagina, encoding='utf-8')
print('modelo-lista', len(pagina))
