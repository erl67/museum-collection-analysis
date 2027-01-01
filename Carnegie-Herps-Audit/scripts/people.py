"""Build the reader's person index without editing the source register or bylines."""
from collections import defaultdict
import re
import unicodedata
from xml.etree import ElementTree as ET

# Use full, checked forms only. An initial and a similar surname are insufficient.
ALIASES = {
    # R201 and R217 share all four members of the Honduran team. Both
    # bylines link Espinal to Zamorano and Solís and Valle to UNAH.
    'Mario Espinal': 'Mario R. Espinal',
    'Carlos O’Reilly': 'Carlos M. O’Reilly',
    'Rony Valle': 'Rony E. Valle',
    # R194 and R195 name the same biology department, institution and coauthor.
    # R201 credits the Honduras donation. The JHT numbers continue the series
    # in R54, which supplies the collector's full name.
    'Gustavo E. Quintero-Díaz': 'Gustavo Ernesto Quintero-Díaz',
    'Josiah Townsend': 'Josiah H. Townsend',
    # Section history and turtle papers, paired field notes, and named contributors
    # in the Bionomia release. The source citation retains its printed byline.
    'C. Jack McCoy': 'C. J. McCoy',
    'C.J. McCoy': 'C. J. McCoy',
    'Greg Watkins-Colwell': 'Gregory J Watkins-Colwell',
    'Aaron Bauer': 'Aaron M. Bauer',
    'Luke Pearson': 'Luke S. Pearson',
    'Gabrielle Berry': 'Gabrielle A. Berry',
    'Greg Pauly': 'Gregory B. Pauly',
    'Coleman Sheehy': 'Coleman M. Sheehy III',
    'D. Laurencio': 'David Laurencio',
    'Clay Corbin': 'Clay E. Corbin',
    # R101 title leaf, chapter I byline and affiliations. R92 and R14
    # give the expanded names. R67 identifies Lindeman with Edinboro.
    'Eliana F. Oliveira': 'Eliana Faria de Oliveira',
    'Guarino R. Colli': 'Guarino Rinaldi Colli',
    'Miguel T. Rodrigues': 'Miguel Trefaut Rodrigues',
    'Peter Lindeman': 'Peter V. Lindeman',
    'W. Selman': 'Will Selman',  # R36 and R106 in the author's CV, pp. 6, 9
    'Stevie R. Kennedy‐Gold': 'Stevie Kennedy-Gold',
    'Jennifer A Sheridan': 'Jennifer A. Sheridan',
    'John J Wiens': 'John J. Wiens',
    'S. Rodgers (as printed)': 'S. Rodgers',
    'Dean C Adams': 'Dean C. Adams',
    'Erica K Baken': 'Erica K. Baken',
    'Geoffrey R Smith': 'Geoffrey R. Smith',
    'Daniel S Moen': 'Daniel S. Moen',
    # R08 printed first page, R26–27 coauthors, R31–32 and R94
    # repeat the same author team and named field, figure and lab roles.
    'Jacob McCartney': 'Jacob A. McCartney',
    'Julio A Lemos-Espinal': 'Julio A. Lemos-Espinal',
    'H Bradley Shaffer': 'H. Bradley Shaffer',
    'James C Rorabaugh': 'James C. Rorabaugh',
    'James Rorabaugh': 'James C. Rorabaugh',
    'J. A. Visnaw': 'Jeanne A. Visnaw',
    'L. Yow': 'Lisa Yow',
    'D. B. Wake': 'David B. Wake',
    'A. Salvador': 'Alfredo Salvador',
    'Anders Rhodin': 'Anders G. J. Rhodin',
    'Jacob A. Mccartney': 'Jacob A. McCartney',
}
# Keep compound family names together and ignore suffixes in the ordering.
FAMILIES = (
    'Nieto-Montes de Oca', 'De Sena', 'da Silva', 'da Costa Prudente', 'de Freitas', 'Díaz Gómez',
    'Gassó Miracle', 'Van Devender', 'Van Noy', 'van Dijk', 'van den Hoek Ostende',
    'Núñez Merchand', 'de Oliveira', 'Turtle Taxonomy Working Group',
)

def surname_key(name):
    plain = re.sub(r'\s+(?:Jr\.?|Sr\.?|II|III|IV)$', '', name)
    family = next((f for f in FAMILIES if plain.endswith(' ' + f) or plain == f),
                  plain.rsplit(' ', 1)[-1])
    def folded(s):
        return ''.join(ch for ch in unicodedata.normalize('NFD', s.casefold())
                       if not unicodedata.combining(ch))
    return folded(family), folded(name), name

# A short account for each person, with all dated source links retained below it.
PROFILES = {
    'Michael A. Ewert': 'Carnegie lists Ewert among McCoy’s collaborators. Researchers used the Louisiana softshell records he collected to document earlier occurrences.',
    'Arthur C. Twomey': 'Twomey joined Carnegie’s bird section in 1936. A paper on the northern range of Boa sigma cites a boa he collected in Mexico in 1945.',
    'Bonnie Isaac': 'Isaac, a Botany collection manager, identified herself as a collector on nine Herpetology records. Bionomia published her statements with the underlying record identifiers.',
    'Richard C. Vogt': 'Vogt held a Mellon postdoctoral fellowship at Carnegie during his map turtle research. He and McCoy supplied observations for later species accounts.',
    'Ian Fisher': 'Fisher listed the Carnegie Section of Amphibians and Reptiles when he coauthored a 2026 note on a gartersnake bite.',
    'Daniel F. Hughes': 'Hughes reported a field observation as a Powdermill author in 2014. His 2015 note gives a university address.',
    'Robert C. Leberman': 'Leberman coauthored the 2008 inventory of amphibians and reptiles at Powdermill Nature Reserve.',
    'John E. Rawlins': 'Rawlins collected a gecko in 1988 and coauthored the 2015 report. The faculty directory lists him as head of Invertebrate Zoology.',
    'Neil D. Richmond': 'Richmond joined the section in 1951. He collected a map turtle with Netting in 1952. The Powdermill inventory credits his fieldwork and prints his middle initial as H.',
    'Dave Smith': 'The 2008 Powdermill inventory credits reserve director Smith for supporting field research.',
    'John W. Wenzel': 'Two field notes in 2014 and 2015 thank Powdermill staff and name Wenzel as director.',
    'Stephen D. Busack': 'The 2006 lizard study lists Busack as a research associate in Herpetology. He also studied how to estimate a snake’s length from its shed skin.',
    'Ellen J. Censky': 'As assistant curator, Censky helped researchers examine specimens. A 2025 study used 60 amphibians she collected before leaving Carnegie in 1998.',
    'Amy Henrici': 'Henrici helped researchers examine specimens for a 2016 lizard study. She also supplied the fossil photograph in Figure 1.',
    'Stevie Kennedy-Gold': 'Kennedy-Gold helped researchers access the collection in 2021 and coauthored a 2025 study of how preservation affects gut microbiome samples.',
    'Mariana P. Marques': 'Marques first visited as a researcher in 2018. Carnegie introduced her as collection manager in 2023. She coauthored a skink study, arranged a treefrog loan and provided collection metadata.',
    'Kaylin Martin': 'Martin helped researchers access frog specimens and arrange accessions in 2019. A 2025 study also credits her for help with the collection.',
    'C. J. McCoy': 'McCoy joined the section in 1964 and later became curator. Subsequent studies cite his descriptions, comparisons and counts.',
    'Chase D. Mendenhall': 'A coauthor from Carnegie’s Section of Birds, Mendenhall helped curate and analyze data, prepare figures and write the 2022 study with Sheridan.',
    'David J. Morafka': 'Morafka collected the lizard in 1971 that a 2026 checklist reports as a new state record for Zacatecas.',
    'M. Moya': 'Moya donated the shed skin that researchers used to estimate the length of a Montpellier snake in a 2016 study.',
    'M. Graham Netting': 'Netting joined the section in 1926. His collecting records help distinguish a skink paratype from a salamander with the same number.',
    'José M. Padial': 'Assistant curator from 2012 to 2016 and later a research associate, Padial helped researchers deposit types, examine specimens and verify records.',
    'Stephen P. Rogers': 'Collection manager from November 2004 through at least 2016. Rogers arranged loans, verified records, measured specimens and photographed types.',
    'Jennifer A. Sheridan': 'Sheridan joined Carnegie as assistant curator in 2018. She led study design, data curation and investigation in 2022 and coauthored the 2025 preservation study.',
    'John J. Wiens': 'Curator from 1995 to 2002, Wiens provided specimen access and contributed measurements and analyses to later salamander studies.',
}

def people_index(papers, appointments, sources):
    """Derive the roster and both person filters from the same identities."""
    works = {p['id']: p for p in papers}
    # R21 already carries the full author list. The archived article explicitly
    # links its second affiliation and its contribution statement to Mendenhall.
    article = ET.parse(sources / 'PMC9745258.xml')
    person, = [x for x in article.findall('./front/article-meta//contrib')
               if x.findtext('name/surname') == 'Mendenhall']
    aff = person.find('xref[@ref-type="aff"]').get('rid')
    affiliation = ' '.join(article.find(f'.//aff[@id="{aff}"]').itertext())
    assert 'Section of Birds' in affiliation and 'Carnegie Museum of Natural History' in affiliation
    contribution = ' '.join(article.find('.//sec[@id="ece39589-sec-0015"]').itertext())
    assert all(s in contribution.split('Chase Mendenhall', 1)[1].split('Paul Yambun', 1)[0]
               for s in ['Data curation', 'formal analysis', 'visualization', 'writing'])
    chase = 'Chase D. Mendenhall'
    assert any(r['name'] == chase for r in works['R21']['roles'])
    if not any(r['name'] == chase and r['cm'] for r in works['R21']['roles']):
        works['R21']['roles'].append(dict(name=chase, cm=True,
            role='Data curation, analysis, visualization and writing',
            at='Section of Birds, affiliation 2 and author contributions',
            url=works['R21']['url']+'#ece39589-sec-0015'))

    verified, names = set(), set()
    for work in papers:
        for r in work['roles']:
            r['name'] = ALIASES.get(r['name'], r['name'])
            if r['name'] == 'S. Rodgers':
                # Keep the unverified spelling searchable in the two articles.
                # It cannot establish a third person or a credit for Rogers.
                r['uncertain'] = True
                continue
            names.add(r['name'])
            if r['cm']:
                verified.add(r['name'])
        work['roles'].sort(key=lambda r: surname_key(r['name']))

    links = defaultdict(list)
    for a in appointments:
        if a['name'] == 'Valerie Warhol':
            continue
        name = ALIASES.get(a['name'], a['name'])
        links[name].append(dict(url=a['url'], locator=a['locator'], period=a['period']))
    for name, wid, locator in [('Amy Henrici', 'R07', 'Acknowledgments and Figure 1'),
                               (chase, 'R21', 'Author contributions')]:
        work = works[wid]
        if not links[name]:
            links[name].append(dict(url=work['url'], locator=locator, period=str(work['year'])))
    # Any newly verified contributor gets a study source even before a separate
    # biographical source becomes available.
    for name in sorted(verified - links.keys(), key=surname_key):
        for work in papers:
            role = next((r for r in work['roles'] if r['name'] == name and r['cm']), None)
            if role:
                links[name].append(dict(url=role.get('url') or work['url'],
                    locator=work['id']+' · '+role['at'], period=str(work['year'])))
    people = []
    for name in sorted(links, key=surname_key):
        roles = dict.fromkeys(r['role'] for p in papers for r in p['roles']
                              if r['name'] == name and r['cm'])
        bio = PROFILES.get(name) or ', '.join(roles) or next(
            a['role'] for a in appointments if a['name'] == name)
        people.append(dict(name=name, role=bio, sources=links[name]))
    return sorted(verified, key=surname_key), sorted(names, key=surname_key), people
