from pathlib import Path
import json, hashlib, datetime, os

ROOT = Path(__file__).resolve().parents[2]
entries = []
checks = []

def add(key, label, typ, fields, tex, volume, locators, parts, records, finding):
    entries.append(dict(key=key, label=label, type=typ, fields=fields, tex=tex))
    scopes=[]
    for ed in ['english','german']:
        for rel, needle in locators:
            p=ROOT/f'out/repo/translations/volume_{volume}'/ed/rel
            if not p.exists(): p=ROOT/f'repo/translations/volume_{volume}'/ed/rel
            lines=p.read_text().splitlines()
            matches=[i+1 for i,l in enumerate(lines) if needle in l]
            assert matches,(key,ed,rel,needle)
            scopes.append({'path':str(p.relative_to(ROOT)), 'lines':matches,
                           'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    checks.append(dict(key=key, volume=volume, source_locators=scopes,
                       relevant_hexagon_parts=parts, sources_of_record=records,
                       finding=finding))

add('AngellMoore1984','AM1984','book',
    dict(author='Angell, Ian O. and Moore, Moreton',title='Projections of Cubic Crystals',
         series='IUCr Teaching Pamphlets',number='12',publisher='University College Cardiff Press for the International Union of Crystallography',
         address='Cardiff',year='1984',isbn='0-906449-16-2',url='https://www.iucr.org/what-we-do/education/pamphlets/projections-of-cubic-crystals'),
    r'Ian O. Angell and Moreton Moore. \emph{Projections of Cubic Crystals}. IUCr Teaching Pamphlet 12. University College Cardiff Press for the International Union of Crystallography, Cardiff, 1984. Electronic edition, IUCr, 2001. \nolinkurl{https://www.iucr.org/what-we-do/education/pamphlets/projections-of-cubic-crystals}.',
    'II',[('sections/translation_sources.tex','Angell')],['II.1','II.4'],
    [{'url':'https://www.iucr.org/sites/default/files/2026-03/pamphlet12.pdf','ref':'turn344296801view4','verified':'Title, authors, pamphlet12, Cardiff publisher,1984 copyright and electronic2001 edition, ISBN on PDF1–2.'},
     {'url':'https://www.iucr.org/what-we-do/education/pamphlets/projections-of-cubic-crystals','ref':'turn898145053view0','verified':'Publisher HTML matches the authors and work.'},
     {'url':'https://www.iucr.org/sites/default/files/2026-03/pamphlet12.pdf','ref':'turn729585618view5','verified':'Table2 on printed7 names the cubic forms, including tetrahexahedra, icositetrahedra and hexoctahedron.'}],
    'Terminology role is supported by Table2, printed p.7. II.1 contains the inherited consultation notice; the ternary-form and crystal-form work lies in II.4. No copied human running prose is asserted.')

add('HahnKlapperMuellerAroyo2016','HKMA2016','incollection',
    dict(author='Hahn, Th. and Klapper, H. and Müller, U. and Aroyo, M. I.',title='Point groups and crystal classes',booktitle='International Tables for Crystallography, Volume A: Space-group symmetry',chapter='3.2',pages='720--776',year='2016',doi='10.1107/97809553602060000930',url='https://it.iucr.org/Ac/ch3o2v0001/contents/'),
    r'Th. Hahn, H. Klapper, U. Müller and M. I. Aroyo. \emph{Point groups and crystal classes}. In \emph{International Tables for Crystallography}, Volume A: \emph{Space-group symmetry}, Chapter 3.2, pp. 720--776, 2016. DOI: \nolinkurl{10.1107/97809553602060000930}.',
    'II',[('sections/translation_sources.tex','Hahn')],['II.1','II.4'],
    [{'url':'https://it.iucr.org/Ac/ch3o2v0001/contents/','ref':'turn898145053view1','verified':'Four authors, title,2016,volumeA,ch3.2,pages720–776,DOI; Table3.2.1.3 pp724–726 names all47 crystallographic face/point forms.'},
     {'url':'https://onlinelibrary.wiley.com/doi/abs/10.1107/97809553602060000930','ref':'turn966948006search2','verified':'Publisher identifies the second online edition,2016; chapter first published8December2016.'}],
    'Exact terminology locators are §3.2.1.2.2 and Table3.2.1.3, pp.724–726. The chapter metadata and subject support the stated crystal-form terminology role.')

add('SOAAnnuityTechnicalTerms','SOA','online',
    dict(author='{Society of Actuaries}',title='Annuity Factor Calculator: Technical Terms',publisher='Society of Actuaries',url='https://afc.soa.org/'),
    r'Society of Actuaries. \emph{Annuity Factor Calculator: Technical Terms}. Society of Actuaries, undated online resource. \nolinkurl{https://afc.soa.org/}.',
    'IV',[('sections/translation_sources.tex','afc.soa.org')],['IV.1','IV.3','IV.4'],
    [{'url':'https://afc.soa.org/','ref':'turn898145053view2','verified':'Corporate author and Technical Terms heading; definitions of deferred, joint-and-survivor, joint-life and single-life annuity, annuitant, mortality table and annual payment timing.'}],
    'The named lexical uses are supported. The page footer says copyright2017; that is not treated as an established publication date. Duplicate existing SOA entries should be consolidated.')

add('DestatisLeibrentenrechner','Destatis','online',
    dict(author='{Statistisches Bundesamt}',title='Rentenrechner für Leibrenten',publisher='Statistisches Bundesamt',url='https://service.destatis.de/DE/leibrentenrechner/'),
    r'Statistisches Bundesamt. \emph{Rentenrechner für Leibrenten}. Statistisches Bundesamt, undated online resource. \nolinkurl{https://service.destatis.de/DE/leibrentenrechner/}.',
    'IV',[('sections/translation_sources.tex','service.destatis.de')],['IV.1','IV.3','IV.4'],
    [{'url':'https://service.destatis.de/DE/leibrentenrechner/','ref':'turn648682631view3','verified':'Official title and terms Leibrente, verbundene Leibrenten, Zinsfuß, Barwert and Sterbetafel.'}],
    'The current official calculator supports the stated German actuarial vocabulary. Calculation dates in the form are not publication dates.')

for lemma,ref,meaning in [('Versur','turn565078286view1','The entry marks the word obsolete and defines company turnover.'),('Punktation','turn565078286view2','Legal sense: nonbinding preliminary contract or draft contract.'),('Kopialien','turn565078286view3','Obsolete plural noun meaning copying fees.')]:
    add('Duden'+lemma,'Duden-'+lemma,'online',
        dict(author='{Dudenredaktion}',title=lemma,booktitle='Duden online',publisher='Cornelsen Verlag',url='https://www.duden.de/rechtschreibung/'+lemma),
        'Dudenredaktion. \\emph{'+lemma+'}. In \\emph{Duden online}. Cornelsen Verlag, undated online entry. \\nolinkurl{https://www.duden.de/rechtschreibung/'+lemma+'}.',
        'IV',[('sections/translation_sources.tex','duden.de/rechtschreibung/'+lemma)],['IV.1','IV.3'],
        [{'url':'https://www.duden.de/rechtschreibung/'+lemma,'ref':ref,'verified':'Publisher dictionary entry, headword, grammatical classification and meaning. Current footer identifies Cornelsen Verlag.'}],
        meaning+' No initial publication date is claimed; current website copyright year is not the entry date.')

add('PONSRedeemable','PONS','online',
    dict(author='{PONS Langenscheidt GmbH}',title='redeemable; non-redeemable',booktitle='PONS Online-Wörterbuch Englisch–Deutsch',publisher='PONS Langenscheidt GmbH',address='Stuttgart',url='https://de.pons.com/%C3%BCbersetzung/englisch-deutsch/redeemable'),
    r'PONS Langenscheidt GmbH. \emph{redeemable; non-redeemable}. In \emph{PONS Online-Wörterbuch Englisch--Deutsch}. PONS Langenscheidt GmbH, Stuttgart, undated online entry. \nolinkurl{https://de.pons.com/%C3%BCbersetzung/englisch-deutsch/redeemable}.',
    'IV',[('sections/translation_sources.tex','de.pons.com')],['IV.1','IV.3'],
    [{'url':'https://de.pons.com/%C3%BCbersetzung/englisch-deutsch/redeemable','ref':'turn627928979view2','verified':'Publisher and Stuttgart imprint; financial entry links redeemable with kündbar and non-redeemable with unkündbar, alongside repayable/redeemable senses.'}],
    'Financial lexical use is directly supported; no date is inferred from copyright footer.')

add('Krome2024Anreden','K2024','online',
    dict(author='Krome, Sabine',title='Frau Professor oder Frau Professorin? — Kongruenz bei Anreden und Titeln',booktitle='Grammatik in Fragen und Antworten. Grammatisches Informationssystem grammis',publisher='Leibniz-Institut für Deutsche Sprache',address='Mannheim',date='2024-05-02',year='2024',url='https://grammis.ids-mannheim.de/fragen/3050'),
    r'Sabine Krome. \emph{Frau Professor oder Frau Professorin? --- Kongruenz bei Anreden und Titeln}. In \emph{Grammatik in Fragen und Antworten}, grammis. Leibniz-Institut für Deutsche Sprache, Mannheim; revision of 2 May 2024. \nolinkurl{https://grammis.ids-mannheim.de/fragen/3050}.',
    'IV',[('sections/translation_sources.tex','Krome')],['IV.1','IV.3'],
    [{'url':'https://grammis.ids-mannheim.de/fragen/3050','ref':'turn344296801view2','verified':'Exact author, title, update2May2024 and official suggested citation; discussion of historical and contemporary female forms of titles.'}],
    'The historical-title terminology role is supported. This source is not evidence that a specific fund recipient was widowed; that inference remains explicitly tied to the historical pension context. The DOI10.14618/grammatikfragen identifies the collection, so the exact article permalink is retained.')

add('GottschedTextGrid2012','G2012','online',
    dict(author='Gottsched, Johann Christoph',title='Grundlegung der deutschen Sprachkunst',series='TextGrid Digitale Bibliothek',publisher='TextGrid Repository',date='2012-01-16',year='2012',version='textgrid:nkxd.0, revision 0',url='https://hdl.handle.net/11858/00-1734-0000-0002-E481-0'),
    r'Johann Christoph Gottsched. \emph{Grundlegung der deutschen Sprachkunst}. TextGrid Digitale Bibliothek, TextGrid Repository, 2012; textgrid:nkxd.0, revision 0. \nolinkurl{https://hdl.handle.net/11858/00-1734-0000-0002-E481-0}.',
    'IV',[('sections/translation_sources.tex','Gottsched')],['IV.1','IV.3'],
    [{'url':'https://www.textgridrep.org/browse/nkxb.0','ref':'turn627928979view0','verified':'Official repository author/title and2012 digital edition citation.'},
     {'url':'https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3Ankxd.0/metadata','verified':'Fetched exact official XML: issued2012-01-16, revision0, PID11858/00-1734-0000-0002-E481-0; local SHA15f62f97e2d92d5432acec02806ca11edc9ae383c3410c1956fdf10398c2f48d.'},
     {'url':'https://www.textgridrep.org/browse/nkxd.0','ref':'turn409955986view1','verified':'II.Theil,III.Hauptstück,I.Abschnitt,§30, printed244–245 distinguishes holders of duties from wives bearing a feminine derivative of the husband’s title.'}],
    'Digital consulted edition and exact lexical paragraph verified. The broad1968–1987 parent-series date in the old note is not an exact publication date for volume8; print-edition metadata refinement remains separate and pending.')

add('GoertzLAI2025','G-LAI2025','online',
    dict(author='Görtz, Ulrich',title='Lineare Algebra I, WS 2020/21',publisher='Universität Duisburg-Essen, Fakultät für Mathematik',address='Essen',date='2025-02-21',year='2025',url='https://math.ug/la1-ws2021/'),
    r'Ulrich Görtz. \emph{Lineare Algebra I, WS 2020/21}. Universität Duisburg-Essen, Fakultät für Mathematik, Essen; version of 21 February 2025. \nolinkurl{https://math.ug/la1-ws2021/}.',
    'IV',[('sections/translation_sources.tex','math.ug/la1-ws2021')],['IV.1','IV.4'],
    [{'url':'https://math.ug/la1-ws2021/','ref':'turn627928979view3','verified':'Author, course title, version21February2025, institutional address.'},
     {'url':'https://math.ug/la1-ws2021/sect0017.html','ref':'turn729585618view4','verified':'§4.1 is Körper; Example4.5 is Die komplexen Zahlen and explicitly uses komplexe Zahlenebene, Realteil and Imaginärteil.'}],
    'The terminology role is supported, but exact existing locator needs refinement from section4.1,Die komplexen Zahlen to section4.1,Körper,Example4.5,Die komplexen Zahlen. URL need not change.')

add('WuerzburgSphaerischeGeometrie','WU-Sphaer','online',
    dict(author='{Universität Würzburg, Didaktik der Mathematik}',title='Einführung in die sphärische Geometrie',series='Projekt mathei',publisher='Universität Würzburg',address='Würzburg',url='https://www.didaktik.mathematik.uni-wuerzburg.de/projekt/mathei/kugelgeo/einfuehr.html'),
    r'Universität Würzburg, Didaktik der Mathematik. \emph{Einführung in die sphärische Geometrie}. Projekt mathei, Universität Würzburg, Würzburg, undated online resource. \nolinkurl{https://www.didaktik.mathematik.uni-wuerzburg.de/projekt/mathei/kugelgeo/einfuehr.html}.',
    'IV',[('sections/translation_sources.tex','uni-wuerzburg.de')],['IV.1','IV.4','IV.6'],
    [{'url':'https://www.didaktik.mathematik.uni-wuerzburg.de/projekt/mathei/kugelgeo/einfuehr.html','ref':'turn344296801view1','verified':'Official university source explains Großkreis/Kleinkreis and sphärischer Abstand as central angle/great-circle arc length.'}],
    'The stated German spherical-geometry vocabulary is supported. No individual author or publication date is displayed; corporate institutional attribution and undated status are retained. HTTP modification dates are not treated as publication dates.')

add('Scholz2004Gauss','S2004','misc',
    dict(author='Scholz, Erhard',title="C.F. Gauss’ Präzisionsmessungen terrestrischer Dreiecke und seine Überlegungen zur empirischen Fundierung der Geometrie in den 1820er Jahren",year='2004',eprint='math/0409578',archivePrefix='arXiv',version='v1',date='2004-09-29',url='https://arxiv.org/abs/math/0409578v1'),
    r'Erhard Scholz. \emph{C.F. Gauss’ Präzisionsmessungen terrestrischer Dreiecke und seine Überlegungen zur empirischen Fundierung der Geometrie in den 1820er Jahren}. arXiv:math/0409578v1, 29 September 2004. \nolinkurl{https://arxiv.org/abs/math/0409578v1}.',
    'IV',[('sections/geodaesie1_264.tex','Scholz')],['IV.5'],
    [{'url':'https://arxiv.org/abs/math/0409578','ref':'turn729585618view0','verified':'Author, exact German title, submission29September2004 and abstract qualify the historical interpretation and lack of a definitive Gauss autograph calculation.'}],
    'The article is a modern historical comparison, not independent authority for Gauss’s printed text. Exact named use is in the new source note to the first higher-geodesy memoir.')

add('Lapaine2022Conformal','L2022','article',
    dict(author='Lapaine, Miljenko',title='Conformal Mapping of a Rotational Ellipsoid to a Sphere. On the occasion of the proclamation of C.F. Gauss as the global surveyor in 2021',journal='zfv – Zeitschrift für Geodäsie, Geoinformation und Landmanagement',volume='147',number='3',year='2022',pages='154--162',doi='10.12902/zfv-0387-2022',url='https://doi.org/10.12902/zfv-0387-2022'),
    r'Miljenko Lapaine. \emph{Conformal Mapping of a Rotational Ellipsoid to a Sphere. On the occasion of the proclamation of C.F. Gauss as the global surveyor in 2021}. \emph{zfv}, 147(3), 2022, pp. 154--162. DOI: \nolinkurl{10.12902/zfv-0387-2022}.',
    'IV',[('sections/geodaesie1_264.tex','Lapaine')],['IV.5'],
    [{'url':'https://geodaesie.info/zfv/zfv-archiv/zfv-147-jahrgang/zfv-2022-3/conformal-mapping-of-a-rotational-ellipsoid-to-a-sphere-on-the-occasion-of-the-proclamation-of-c-f-gauss-as-the-global-surveyor-in-2021','ref':'turn167582555view1','verified':'Publisher author/title/issue3(2022), first154,last162,DOI; issue archive identifies147thyear.'}],
    'The publisher abstract directly confirms the modern rotational-ellipsoid-to-sphere mapping topic. This is supplementary terminology/context rather than a parallel translation.')

add('GaussKempeMonge','GK-Monge','misc',
    dict(author='Gauss, Carl Friedrich',translator='Kempe, Marius',title='Review of Gaspard Monge’s Géométrie descriptive',publisher='Marius Kempe',url='https://mariuskempe.github.io/Writing/Gauss.pdf'),
    r'Carl Friedrich Gauss. \emph{Review of Gaspard Monge’s Géométrie descriptive}. English translation by Marius Kempe, undated, 2 pp. Author-hosted translation of \emph{Göttingische gelehrte Anzeigen} (1813), pp. 1206--1208; reprinted in \emph{Werke}, IV, pp. 359--360. \nolinkurl{https://mariuskempe.github.io/Writing/Gauss.pdf}.',
    'IV',[('sections/monge1813_sources.tex','Kempe')],['IV.6'],
    [{'url':'https://mariuskempe.github.io/Writing/Gauss.pdf','ref':'turn521451030view0','verified':'Two-page author-hosted PDF explicitly credits translated by Marius Kempe, names Gauss, and gives original1813pp1206–1208 andWerkeIV359–360.'}],
    'The visible English text is the corresponding Monge review, so the parallel-translation role is supported. The descriptive title is supplied in the bibliography; no publication year is invented.')

add('GaussDworschak1977','GD1977','article',
    dict(author='Gauss, Carl Friedrich',translator='Dworschak, H. G.',title='Solution to Problem 233',journal='Eureka',volume='3',number='9',year='1977',month='November',pages='253--257',url='https://cms.math.ca/wp-content/uploads/crux-pdfs/Crux_v3n09_Nov.pdf'),
    r'Carl Friedrich Gauss. \emph{Solution to Problem 233}. Translated, with explanatory footnotes, by H. G. Dworschak. \emph{Eureka}, 3(9), November 1977, pp. 253--257. \nolinkurl{https://cms.math.ca/wp-content/uploads/crux-pdfs/Crux_v3n09_Nov.pdf}.',
    'IV',[('sections/rumker1850_sources.tex','Dworschak')],['IV.6'],
    [{'url':'https://cms.math.ca/wp-content/uploads/crux-pdfs/Crux_v3n09_Nov.pdf','ref':'turn409955986view0','verified':'OfficialCMS issue frontmatter namesEureka3(9),November1977; p253editor creditsDworschak and his explanatory footnotes, preceding Problem233proposedbyViktorsLinis.'},
     {'url':'https://cms.math.ca/wp-content/uploads/crux-pdfs/Crux_v3n09_Nov.pdf','ref':'turn167582555view2','verified':'Solution concludes on257 immediately beforeProblem234.'}],
    'Translator is not the author of Gauss’s solution. Problem proposal begins on252; the translated solution itself runs253–257. CurrentCMSarchivebrandingCrux does not replace the issue’s historical titleEureka.')

def write():
    p=ROOT/'out/bibliography/II_IV_additional_verified.json'
    result={'entries':entries,'verification':{'worker':'vi_german','checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'status':'Verified entries are ready for integration; pending additional named works are listed separately. No source edition is edited by this preparation script.'},
            'pending_additional_named_works':['Gottsched critical print edition exact volume8 metadata','Gauss English mapping1828 full journal data','Heath consulted Dover2002 digital source versus1897 basis and lawful publisher URL','Cantor exact consulted volume1 imprint','Glaisher Table,Mathematical1911 primary volume/pages','Valentini German–Italian entry ange blich exact volume/leaf','New notes’ separately named historical reviewed books and first printings: complete citation inventory already sent root; exact publication-record checks in progress.']}
    q=p.with_suffix('.json.tmp');q.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');os.replace(q,p)
    print(p.relative_to(ROOT),len(entries),'pure entries',hashlib.sha256(p.read_bytes()).hexdigest())

if __name__=='__main__':write()
