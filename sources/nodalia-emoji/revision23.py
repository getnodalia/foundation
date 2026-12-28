# SPDX-License-Identifier: OFL-1.1
from forms23 import *
import revision22 as prior
from planes23 import sculpt,faces,cut,original
from revision11 import ident
from inventory import rows
keys=list(rows)
reasons={395:'Muñecas oblicuas, pulgares enfrentados y dedos recogidos bajo el arco de los índices'}
def base(i):return (173+(i-173)//6*6) if 173<=i<=412 else 413 if 413<=i<=438 else (439+(i-439)//6*6) if 439<=i<=468 else i
reasons.update({173: 'Saludo con la palma inclinada, dedos escalonados y el pulgar libre', 179: 'Dorso con uñas, tendones y nudillos iluminados', 185: 'Apertura en abanico desde los nudillos, con distintos largos de dedo', 191: 'Palma de frente, dedos juntos y pulgar separado del índice', 197: 'Dos pares de dedos con una abertura central en V', 203: 'Mano hacia la derecha con arco tenar, yemas y muñeca alineada', 209: 'Mano hacia la izquierda con arco tenar, yemas y muñeca alineada', 383: 'Dos manos superpuestas con el dorso en primer plano y una sombra de contacto', 389: 'Antebrazos visibles y pulgares enfrentados bajo los trazos del gesto', 401: 'Palmas abiertas y giradas, con los pulgares hacia el centro', 407: 'Manos en cuenco con los meñiques juntos y el pulgar por fuera'})
reasons.update({257: 'Victoria con dos dedos extendidos y el pulgar apoyado sobre el anular', 263: 'Dos dedos cruzados a distinta profundidad con sombra en el cruce', 269: 'Índice por delante del pulgar con tres dedos flexionados en escorzo', 275: 'Pulgar abierto junto al índice, el meñique y los dos dedos recogidos', 281: 'Índice y meñique alzados con el pulgar sobre los otros dos dedos', 323: 'Índice levantado con los otros tres dedos doblados hacia la palma', 359: 'Puño cerrado con el pulgar por delante y cuatro nudillos a distinta altura'})
reasons.update({239: 'Un círculo entre índice y pulgar con tres dedos abiertos detrás', 245: 'Las yemas convergen sobre el pulgar con los dedos escalonados en escorzo', 251: 'Pinza con el índice sobre el pulgar, tres dedos doblados y sombra en la palma'})
reasons.update({287: 'Gesto de llamada con el meñique libre y tres dedos sobre la palma', 335: 'Pulgar hacia arriba con los cuatro dedos cerrados sobre la palma', 341: 'Pulgar hacia abajo, con los dedos curvados alrededor del puño', 347: 'Pulgar hacia la izquierda con los cuatro dedos recogidos en alturas distintas', 353: 'Pulgar hacia la derecha con los cuatro dedos recogidos en alturas distintas', 365: 'Puño visto de frente con el pulgar bajo los dedos y el meñique en segundo plano', 439: 'Dos palmas unidas de perfil, con la línea de contacto y el puño de la manga'})
reasons.update({215: 'Dedos caídos y pulgar detrás de la palma con sombras entre falanges', 221: 'Palma ofrecida con el pulgar elevado y la base de los dedos en sombra', 227: 'Empuje hacia la izquierda con el talón de la mano y el índice en primer plano', 233: 'Empuje hacia la derecha con el talón de la mano y el índice en primer plano', 293: 'Índice hacia la izquierda con uña en escorzo y nudillos iluminados', 299: 'Índice hacia la derecha con uña en escorzo y nudillos iluminados', 305: 'Índice hacia arriba con el dorso y los nudillos modelados', 311: 'Dedo corazón con uña visible y sombra entre los nudillos', 317: 'Índice hacia abajo con los dedos curvados en segundo plano', 371: 'Puño hacia la izquierda con el pulgar delante del índice flexionado', 377: 'Puño hacia la derecha con el pulgar delante del índice flexionado', 413: 'Apretón con sombra de contacto entre las manos y yemas en primer plano', 445: 'Dedos sobre el lápiz con sombra en el apoyo del pulgar', 451: 'Tres uñas almendradas y pincel con esmalte sobre la uña exterior', 457: 'Mano sobre el móvil con las yemas en relieve y el pulgar por delante', 463: 'Bíceps, antebrazo y puño con volúmenes separados en el pliegue del codo'})
reasons.update({31: 'Palmas giradas hacia fuera con los pulgares al centro', 32: 'Dorso sobre la sonrisa con el pulgar junto a la mejilla', 33: 'Dorso en diagonal sobre la boca, uñas y tendones visibles', 34: 'Luz sobre las falanges que deja un ojo visible entre los dedos', 36: 'Pulgar contra la mejilla y apoyo de la barbilla en el índice', 37: 'Saludo con los dedos en escorzo y una sombra bajo la mano'})
notes={i:reasons[base(i)] for i in range(1,len(keys)+1) if base(i) in reasons}
@lru_cache(None)
def artwork(i):
    n=base(i);t=i-n;p=skin(t if t<6 else 0)
    from hands24 import tiny,polish
    if n==269:return tiny(p)
    if n==451:return polish(p)
    if n==395:return heart(p)
    if n in (173, 179, 185, 191, 197, 203, 209, 383, 389, 401, 407):return opened(p,n)
    if n in (257, 263, 269, 275, 281, 323, 359):return grip(p,n)
    if n in (239, 245, 251):return detail(p,n)
    if n in (287, 335, 341, 347, 353, 365, 439):return closure(p,n)
    if n in (215, 221, 227, 233, 293, 299, 305, 311, 317, 371, 377, 413, 445, 451, 457, 463):return sculpt(i,n)
    if n in (31, 32, 33, 34, 36, 37):return faces(p,n)
    raise ValueError(i)
def extra(k,a):
    i=ident(k)
    if i not in notes:return prior.extra(k,a)
    prefix=original(i)[:cut[i]] if i in cut else []
    return prefix+[(f'AC{j:04X}',d,tr) for j,(d,c,v,tr) in enumerate(artwork(i))]
def flat_master(k,a):
    i=ident(k)
    if i not in notes:return prior.flat_master(k,a)
    prefix=original(i)[:cut[i]] if i in cut else []
    return prefix+[(c,d,tr) for d,c,v,tr in artwork(i) if c]
def shade23(i,c,index):
    assert c.startswith('AC'),(i,c)
    return paint(artwork(i)[int(c[2:],16)],index)
