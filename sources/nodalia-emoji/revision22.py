# SPDX-License-Identifier: OFL-1.1
"""R22. Projected hands and expressions drawn in the 100-unit design square."""
from revision11 import P,T,D,ident,layers
from revision10 import round_base,cheeks
import revision21 as prior
notes={
35:'Índice de perfil sobre los labios, dedos recogidos y pulgar al fondo',
51:'Sacudida oblicua con una estela corta en las cejas, los ojos y la boca',
52:'La cara gira hacia un lado y las líneas cruzan las mejillas en horizontal',
53:'La mirada y la sonrisa bajan hacia la barbilla en un arco vertical',
87:'Rubor coral difuminado, ojos con volumen y pequeños reflejos sobre la mirada frontal',
**{i:'Índices curvados arriba, pulgares enfrentados abajo y tres dedos detrás de cada índice' for i in range(395,401)}}

def twin(z,flat=False):
    if flat:return [p for item in z for p in ([item]+T([item],mirror=True))]
    return z+T(z,mirror=True)

def surprise(flat):
    z=round_base()[:14]
    z+=P('FFF3B5','M20 20C30 5 66 4 80 20Q85 31 50 30Q17 30 20 20Z') if not flat else P('FFEE94','M28 16C36 7 62 6 72 16Q54 13 28 16Z')
    if not flat:
        for x,key in [(24,'FF7561'),(76,'FF7562')]:
            z+=D(key,x,66.4,16,11.3)
    else:
        for c,r in [('FFAE39',14.8),('FF9742',12),('FF8247',9.5),('FF7149',6)]:
            z+=twin(D(c,24,66.3,r,r*.61),True)
    # The white ball is inset in the orbital shadow. No large star reflections.
    eye=D('E78331',21.7,43.2,18.3,23.1)+D('98735A',21.7,42.1,17.95,22.85)
    eye+=D('FDFDFB',21.7,42,16.9,21.65)
    eye+=D('231622',20.75,41.55,6.65,8.35)+D('130F18',20.75,41.38,6.15,7.88)
    eye+=D('E0DEEA',18.9,38,1.08,1.24)
    eye+=P('753318','M11.5 26.4C15 18.5 23.8 12.9 32.5 13.45C36.3 13.7 36.1 17.1 33.25 17.2C23 16.8 17.3 20.7 11.5 26.4Z')
    z+=twin(eye,flat)
    z+=layers(('ED8429','M34.2 84Q49 82 66 84Q68 87.6 64.8 90Q50 93.3 35.2 90Q32 88 34.2 84Z'),
      ('683622','M36 82.4Q50 83.1 64 82.4C67.7 82.3 68 87.9 64.2 88Q50 88.9 35.8 88C32 87.9 32.3 82.3 36 82.4Z'))
    return z

def hush(flat):
    z=round_base()+cheeks(55.8,8.1,22.5)
    z+=twin(D('362033',32.9,38.2,5.55,7.28),flat)
    z+=D('FFFFEC',31.3,35.6,1.75)+D('FFFFEC',65.5,35.6,1.75)
    # A short pursed lip is behind the radial side of the index.
    z+=layers(
      ('E18225','M39 57Q41 52.3 50 52C59 51 65 56.9 57 59.4Q49 62 41 59Q39 58 39 57Z'),
      ('552233','M40 56.3C42 52.6 47 54.2 50 53.8C55 53 60.8 53.9 60 56.6Q59.8 58.2 54 58.1L46 58.4Q38.5 58.9 40 56.3Z'))
    if not flat:z+=D('C55824',54,72,16,19)+D('BE551C',55,58,8,15.5)
    z+=layers(
      # The little and ring fingers sit behind the nearer knuckle.
      ('983F1C','M33 95Q30 76 43 65L45 47C45.7 39 55.8 39.8 55.7 47L55.8 62Q61 64 62 71C66 65 72.8 68.6 70.7 74L65 86Q60 96 48 101C39 105 33 102 33 95Z'),
      ('C7631B','M44 67C58 66 65 77 60 87L53 96L42 92Z'),
      ('F69B27','M45 77Q51 76 57 74C64 76 60 85 55 86Q47 89 45 77Z'),
      ('DF7B22','M44 82C60 85 53 95 47 92L42 89Z'),
      # The thumb sweeps diagonally up at the far side.
      ('FAB128','M39 90Q50 92 57 83L64 71C66.5 67 71 69.5 69.3 73.5C65 82 64 89.9 52.1 97Q46 101 41 100Z'),
      ('FFE279','M60.5 80Q64.4 69 67.7 70Q70 70 68.1 74Q66.1 77.4 60.5 80Z'),
      # Index with a slightly tapered distal pad. No frontal nail.
      ('FFC944','M43.7 68Q45 57 46.2 46.6C46.9 41.3 54.4 41.1 54.4 47.2L54.35 66.7Z'),
      ('FFDD70','M47 58.2Q46.4 55.8 47.6 46.3C48.3 43.4 51.8 43.1 52.8 46.4C50.6 44.8 49.5 47.7 49.4 51.9L48.7 57.3Z'),
      ('D97B24','M45.9 55.6Q48.1 54.9 50.2 55.8L46 55.95Z'),
      # The index base, side of palm, and flexed middle finger form a single curve.
      ('9F461B','M33 94C31 79 38 62 48 60C55 58 62 63 62 71C62 77 56 85 49 81Q49 88 56 86Q51 94 43 95Z'),
      ('FFCE41','M34.25 96C32 80 39.6 63.1 48 61.5C54.9 60 61.4 64.8 60.5 72.3C60 77.2 56.8 81.7 52.2 80.4Q49.85 79.8 50 76.6L50.3 72.8Q46.3 74.4 47.3 81Q48 88 55.4 87C53.7 92 49.3 97.4 44 100Q35 104.1 34.25 96Z'),
      ('F29527','M46.8 84.9C44 79 45.4 72 50.8 71Q47.4 77.2 49.8 81.2C51 84.3 53 85.6 55 86.8Q49.9 87.6 46.8 84.9Z'),
      ('FFE57E','M38.6 81C38.8 71 45.1 62.7 51 63.2Q56.3 63.7 57.3 68.1C51 62.8 43.5 68.7 38.6 81Z'))
    return z

def shiver(flat):
    z=round_base()
    # Coaxial afterimages carry the vibration through the eyes and mouth.
    shape=D('3D2331',35,42.5,5.7,7.15)+D('3D2331',65,42.5,5.7,7.15)
    shape+=P('613020','M22 33C24 26 35 23 40.1 26.5Q42.6 28.5 39.1 29.7C32 28 26 30 22 33Z M78 33C76 26 65 23 59.9 26.5Q57.4 28.5 60.9 29.7C68 28 74 30 78 33Z')
    shape+=D('50202D',50,68.3,10.5,11.1)
    for dx,dy,rot,key in [(-3,-.9,13,'E88B29'),(3,.9,23,'CE7221')]:
        z+=T([(key,d,m) for _,d,m in shape],50+dx,51+dy,1,rot)
    z+=T(shape+D('AD4250',50,73.75,6.4,3.8)+D('FFEBCD',33.7,40,1.28)+D('FFEBCD',63.7,40,1.28),50,51,1,18)
    path=layers(('355B85','M-1.4 30.3Q4 14.8 21.6 5.6C26.1 3.2 28.4 6.8 25.3 9Q9.5 18.6 2 32.1C.2 35.3 -2.7 34.6 -1.4 30.3Z'),('639AC1','M-4.2 21.8Q-.8 10.1 11.6 4Q15.1 2.4 15 5.9Q4 12.6 -1.6 23.3Q-4.5 25.9 -4.2 21.8Z'))
    return z+path+T(path,50,51,1,180)

def gesture(i,flat):
    z=round_base()
    if i==52:
        # Project the far eye toward the left silhouette. Shorten it horizontally.
        z+=layers(('442435','M10.8 44C15.2 48.8 23.1 50.3 28.3 45C29.7 43.6 30.8 44.9 30.2 46.9C26.4 58.8 12.8 55.3 9.5 45.2Q9.1 43.1 10.8 44Z M44 45C52 50.2 59.7 49.4 65 43.2Q66.8 41.6 66.6 44.4C64 55 49.6 60 42.7 46.5Q41.7 43.2 44 45Z'),
          ('582532','M20.9 64C29 70.8 43.3 71.9 57.3 61.6C59 60.4 60.3 62.4 58.4 64.8C47.7 78.9 28.2 79 19.2 65.8Q18 63 20.9 64Z'),
          ('305882','M-3.8 53C.5 56.4 7 58.8 17.6 59.7Q21 60.4 18.4 62Q6.3 63.5 -3 59Q-5.3 57 -3.8 53Z M77 53.8C87 52.7 97.4 49.4 102.2 45.8Q105.3 44.1 104.1 48.9C100.3 54.2 86.7 57.3 77.9 57.3Q72.5 57.2 77 53.8Z'),
          ('5187B2','M.8 62.7Q7.7 66.1 18 65.5Q20 66.5 18.5 67.8Q8.3 70.3 .4 66.7Q-1.9 64.6 .8 62.7Z M80.5 60.6Q94 59.1 101.9 54.5Q105.2 54.4 103.4 58Q95.1 64 80.8 64Q77.7 62.3 80.5 60.6Z'))
    else:
        eye=P('442435','M24.7 53.3Q34 61.1 43.3 54.1C44.8 52.8 46 53.8 45.1 56.2C41.9 65.9 26.3 66 23.4 55Q22.9 52.5 24.7 53.3Z')
        z+=twin(eye,flat)+P('582532','M31.4 72.3Q49.9 84.3 68.6 72.3Q71 71.1 70.3 73.6C60.8 86.4 39.4 86.4 29.7 73.6Q29 71.1 31.4 72.3Z')
        z+=layers(('305882','M23.1 5C17.9 13.3 15.1 22.9 16.5 37Q17.7 40.7 19.4 37.4Q19.9 20.2 27.8 7.3Q28.8 3.5 23.1 5Z M15.1 68C15.2 79.6 19.3 90.1 26.4 97Q30.6 99.3 30 95.1Q21.7 82.9 18.4 68Q16.4 64.9 15.1 68Z'),
          ('5187B2','M15.8 5.7C12 10.5 8.3 20.4 9.4 31.3Q10.6 34.9 12.2 31.3Q12.4 18.8 19.4 7.9Q20.1 4.7 15.8 5.7Z M9.1 73.1Q7.8 87.6 17.9 97.3Q21.8 99 21.4 95.4Q14 84.5 12 73Q10.4 70.3 9.1 73.1Z'))
    return z

def apply(k,a,flat):
    i=ident(k)
    if i==87:return surprise(flat)
    if i==35:return hush(flat)
    if i==51:return shiver(flat)
    if i in (52,53):return gesture(i,flat)
    if 395<=i<=400:
        from hearts22 import hands
        return hands(i-395,flat)
    return (prior.flat_master if flat else prior.extra)(k,a)
def extra(k,a):return apply(k,a,False)
def flat_master(k,a):return apply(k,a,True)
