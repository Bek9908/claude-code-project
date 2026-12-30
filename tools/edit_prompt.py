import json,sys
p=json.load(open(sys.argv[1]))['trigger']['derived_state']['prompt']
def r(a,b):
    global p
    assert p.count(a)==1, a[:40]; p=p.replace(a,b)
r("   - ep21 «Say Hello» (Drive id 1KrBDHz1_1gZG4GHwfAnV0z7h96rY6_-F, друг Tilly the turtle, фраза для описания «Say hello song for kids»), папка «Little Leo — серии 20-21»;\n","")
r("фраза «Winter clothes song for toddlers»), папка «Little Leo — серия 24».",
  "фраза «Winter clothes song for toddlers»), папка «Little Leo — серия 24»;\n   - ep25 «Potty Time» (Drive id 1d7ADyQEO271iCpToZFCHcifQC_m7AsIA, друг Bella the bear, тема — горшок: сесть, вытереться, смыть, помыть руки, фраза «Potty training song for toddlers»), папка «Little Leo — серии 25-26»;\n   - ep26 «Listening Ears» (Drive id 1w2Nyyo1pg5lB7jFbWAvmoxLNsjx-xMO6, друг Ellie the elephant, тема — слушать: уши открыты, смотреть на говорящего, тихие губы, фраза «Listening song for kids»), папка «Little Leo — серии 25-26».")
r("trash in the bin, bundle up for winter.","trash in the bin, bundle up for winter, potty time, listening ears.")
r("turtle, koala, raccoon, fox —","turtle, koala, raccoon, fox, bear, elephant —")
r("ep02–ep24: file","ep02–ep26: file")
r("скачай kids_generator_v6.tar.gz с Drive (id 1LygGZrQWTjPuvzwlPAqxpROHfUvlQRSB; генератор v2 с исправленным исчезновением подписи в конце, серии до ep24)",
  "скачай kids_generator_v7.tar.gz с Drive (id 1YtN9JP9-BmJTBedBXy31kk4pp86pBFkI; генератор v2 с исправленным исчезновением подписи в конце, серии до ep26)")
r("и 1hIDIsRDkG8wtK93eS_seYxncvhWUBRkK (v5 до ep23)","1hIDIsRDkG8wtK93eS_seYxncvhWUBRkK (v5 до ep23) и 1LygGZrQWTjPuvzwlPAqxpROHfUvlQRSB (v6 до ep24)")
open(sys.argv[2],'w').write(p)
