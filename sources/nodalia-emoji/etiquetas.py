# SPDX-License-Identifier: MIT
"""Spanish captions for the proof sheets. Keep the Unicode label for search."""
def label_tiles(keys):
    d={}
    def block(n,labels,count=1):
        for i,s in enumerate(labels.split('|')):
            for k in keys[n-1+i*count:n-1+(i+1)*count]:
                d[k]=s
    block(1129,'Bomberos|Bombero|Bombera|Policía|Hombre policía|Mujer policía|Detective|Detective · hombre|Detective · mujer',6)
    block(1207,'Construcción|Obrero|Obrera',6)
    block(1243,'Persona con turbante|Hombre con turbante|Mujer con turbante|Persona con gorro',6)
    block(1309,'Mujer embarazada|Hombre embarazado|Persona embarazada|Lactancia|Mujer con biberón|Hombre con biberón|Persona con biberón|Bebé ángel',6)
    block(1509,'Masaje facial|Masaje · hombre|Masaje · mujer',6)
    for n,s in [(1545,'Caminando'),(1563,'Paso a la derecha'),(1581,'De pie'),(1599,'De rodillas'),(1617,'De rodillas a la derecha')]:
        forms=['mujer','hombre'] if n in (1563,1617) else ['hombre','mujer']
        block(n,'|'.join([s]+[s+' · '+v for v in forms]),6)
    for n,s in [(1635,'Bastón blanco'),(1671,'Silla de ruedas eléctrica'),(1707,'Silla de ruedas manual')]:
        for j,t in enumerate(['',' · hombre',' · mujer']):
            block(n+j*12,s+t+'|'+s+t+' · derecha',6)
    block(1779,'Ballet|Mujer bailando|Hombre bailando|Persona levitando|Orejas de conejo|Hombres con orejas de conejo|Mujeres con orejas de conejo',6)
    for n,s in [(1821,'Orejas de conejo'),(1841,'Hombres con orejas'),(1861,'Mujeres con orejas')]:
        block(n,s,20)
    block(2255,'De la mano|Mujeres de la mano|Mujer y hombre de la mano|Hombres de la mano',26)
    block(2359,'Beso',104)
    block(2463,'Pareja con corazón',104)
    block(2620,'Caniche')
    block(2624,'Cara de gato')
    block(2632,'Alce')
    block(2643,'Cara de cerdo')
    block(2654,'Elefante|Mamut|Rinoceronte|Hipopótamo')
    block(2666,'Erizo|Murciélago')
    block(2678,'Pavo|Gallina|Gallo|Pollito saliendo del huevo|Pollito|Pollito de frente|Pájaro|Pingüino|Paloma|Águila|Pato|Cisne|Búho|Dodo|Pluma|Flamenco|Pavo real|Loro|Ala|Pájaro negro|Ganso|Ave fénix')
    block(2701,'Cocodrilo|Tortuga|Lagarto|Serpiente|Cara de dragón|Dragón|Saurópodo|Tiranosaurio')
    block(2711,'Delfín|Orca|Foca|Pez|Pez tropical|Pez globo|Tiburón')
    block(2722,'Cangrejo|Langosta|Gamba|Calamar|Ostra|Caracol|Mariposa|Mariposa monarca')
    block(2731,'Hormiga|Abeja|Escarabajo')
    block(2736,'Cucaracha')
    block(2739,'Escorpión')
    block(2742,'Gusano')
    block(2754,'Tulipán|Jacinto|Brote')
    block(2758,'Árbol de hoja perenne')
    block(2771,'Seta|Árbol sin hojas')
    block(3214,'Bata de laboratorio|Chaleco reflectante|Corbata|Camiseta|Vaqueros|Bufanda')
    block(3222,'Calcetines|Vestido|Kimono|Sari|Bañador|Calzoncillos|Pantalones cortos|Bikini')
    block(3231,'Abanico')
    block(3237,'Chancla|Zapato de hombre|Zapatilla de deporte')
    block(3241,'Bailarina|Zapato de tacón')
    return d
