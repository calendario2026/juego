"""Escribe public/data/historia_dialogos.json (todas las conversaciones de la historia) y actualiza la introducción.
Cada línea: (quien, texto, opciones_extra). quien = id de personaje de characters.json (el retrato y el color salen de ahí).
Extras: expresion, antes (evento al mostrarse la línea), evento (evento al salir), estilo."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(AQUI, '..', 'public', 'data')
P, AL, MA, VI, LO, RO, SA = 'protagonista', 'alcalde', 'manifestante_lider', 'vigilante', 'loco', 'rogelio', 'sacerdote'
def L(q, t, **k): d = {'quien': q, 'texto': t}; d.update(k); return d
def P_(t, **k): return L(P, t, **k)
def N(t, **k): return L(None, t, estilo='narrador', **k)
H = {}
H['h_intro'] = [L(P, 'Por fin en Baeza, hoy siento que va a ser un día productivo…', evento='paso:s_alcalde'),
 L(P, '¿El alcalde? Qué raro, iré a ver qué quiere.'),
 {'texto': 'Muévete con AWSD o las flechitas. Mantén Shift para correr. Pulsa Intro para hablar y abrir puertas. J abre las misiones, I el inventario y M el plano.',
  'textoMovil': 'Muévete con la cruceta. Mantén pulsado el botón de la zapatilla para correr. A habla y abre puertas. En MENÚ tienes misiones, inventario y plano.'}]
# ---- Misión 1
H['h_alcalde_1'] = [L(AL, '¡Marta, qué alegría verte! Me encantó tu libro.', expresion='feliz'), L(P, 'Ay gracias. ¿Para eso me has llamado?', expresion='feliz'),
 L(AL, 'Para nada. Te he llamado porque tengo un problema bastante gordo y creo que solo tú puedes solucionarlo.', expresion='serio'), L(P, '¿Qué ha pasado?'),
 L(AL, 'Un grupo de gente llamado Baeza Gatuna ha estado toda la mañana ocupando el Paseo con sus manifestaciones. ¡Y parece que no van a parar!', expresion='sorpresa'),
 L(AL, 'Los vecinos llevan quejándose del ruido todo el día, pero yo como alcalde no puedo ordenar disolver ni echar a los manifestantes.'),
 L(P, 'Bueno, ¿y qué quieres que haga?'), L(AL, 'Necesito que hables con ellos y consigas que despejen el Paseo. Que se trasladen a otra zona.', evento='paso:s_paseo')]
H['h_alcalde_paseo'] = [L(AL, 'Los de Baeza Gatuna siguen en el Paseo (la plaza grande, al suroeste). ¡Confío en ti, Marta!')]
H['h_alcalde_2'] = [L(AL, '¡Buen trabajo, Marta! Por fin hemos recuperado la tranquilidad en el Paseo.', expresion='feliz'),
 L(AL, 'Pero ahora tengo otro problema. En el Albacara hay un hombre que está dando problemas. Varias mujeres se han quejado porque no para de acercarse a ellas y preguntarles cosas. Parece que las está acosando.', expresion='serio'),
 L(P, 'Es bastante probable que le conozca…'), L(AL, '¿Sí? Pues a ver si puedes ir a echar un vistazo.', evento='paso:s_albacara')]
H['h_alcalde_despues'] = [L(AL, 'Gracias por todo, Marta. Baeza tiene suerte de contar contigo.', expresion='feliz')]
H['h_alcalde_antes'] = [L(AL, 'Hola, Marta. Cuando estés lista, hablamos.')]
H['h_manif_1'] = [L(P, 'Hola, ¿me puedes dejar el megáfono?'), L(MA, '¿El megáfono? Sí, claro. ¿Para qué?', expresion='sorpresa'),
 L(P, 'Yo también quiero manifestarme.', evento='flag:megafono'), N('(El manifestante te entrega el megáfono.)'),
 L(P, '¡Atención, pueblo de Baeza, Baeza Gatuna no va a la aceituna!', estilo='megafono'),
 L(P, '¡Ahora en serio! ¡Me ha mandado el Alcalde! ¡Tenéis que despejar el Paseo y trasladar vuestra concentración a otra zona! ¡Así que venga, a mover el culo, que lleváis aquí todo el día dando por saco!', estilo='megafono'),
 N('(Marta hace una pausa y respira hondo…)'),
 L(P, '¡Y otra cosa! ¡Si alguno todavía no me conoce, que me busque en Google! ¡Que luego decís que no hay cultura en Baeza!', estilo='megafono'),
 N('Los manifestantes se quedan mirándose. Algunos protestan, otros recogen sus pancartas y empiezan a marcharse Paseo abajo.', evento='marcha:manif'),
 N('El Paseo ha quedado libre.', evento='flag:paseo_libre;paso:s_alcalde2')]
H['h_manif_resto'] = [L(MA, '¡Baeza Gatuna no va a la aceituna! ¡Eso es lo que decimos!', expresion='enfado')]
GATOS = ['¡Los gatos de Baeza tienen derecho a una siesta al sol! ¡Es lo mínimo!', 'Exigimos más cuencos de agua en cada plaza. Los gatos también tienen sed, ¿sabes?',
 '¡Un gato, un voto! Bueno… un gato, una ración de atún al día.', 'Mi gato dice que esta manifestación es un éxito. Bueno, no dice nada, pero ronronea.',
 'Yo vengo por los derechos de los gatos. Y por los bocadillos, no te voy a engañar.', '¡Derechos felinos ya! Cada gato merece una caja de cartón. Es la ley.',
 'Shhh, estamos en plena protesta. ¡Libertad para los gatos callejeros!']
for i, t in enumerate(GATOS, 1): H[f'h_gato_{i}'] = [L(['manifestante_a', 'manifestante_b', 'manifestante_c'][i % 3], t)]
PN = ['Baeza en diciembre es una maravilla. Eso sí, el frío se mete en los huesos.', 'Dicen que en el Albacara hay un hombre muy raro. Yo no me acerco.',
 'Si buscas la catedral, sube por la plaza. No tiene pérdida.', 'Mi nieto dice que Baeza es aburrida. ¡Si hay más que ver que en Madrid!',
 'Hoy hay mucho movimiento. Entre los de la pancarta y el alcalde, esto es un no parar.', '¿Has probado las tapas de aquí? Pide ochíos, no te arrepentirás.',
 'Qué bonitas están las murallas de Baeza, ¿verdad?', 'Me han dicho que ha vuelto una escritora al pueblo. ¡A ver si la veo!',
 'Siempre huele a tiza y a café en este patio.', 'Aquí estudió media Baeza. Y la otra media también quiso.', '¡Shh! Que en la catedral hay mucho eco.',
 'Qué paz se respira aquí dentro.', 'Ponen unos cafés buenísimos en este sitio.', 'Hoy hay mucha gente, ¿eh?', 'Dicen que la puerta del fondo está siempre cerrada con llave…']
for i, t in enumerate(PN, 1): H[f'h_pn_{i}'] = [L(f'pn_{i:02d}', t)]
H['h_manif_a'] = [L('manifestante_a', '¡Nuestra pancarta es la mejor del Paseo!')]
H['h_manif_b'] = [L('manifestante_b', '¿Que despejemos? ¡Si acabamos de llegar… esta mañana!')]
H['h_manif_c'] = [L('manifestante_c', 'Yo solo vine por los bocadillos.')]
# ---- Misión 2
H['h_vig_1'] = [L(VI, '¡Eh, eh! ¿Adónde vas? No puedes pasar. Se está liando ahí dentro y no quiero que entre más gente.', expresion='enfado'), L(P, 'Ya lo sé. Me lo ha dicho el alcalde.'),
 L(VI, '¿El alcalde? ¿Pero tú quién eres?'), L(P, 'Marta Cruz.'), L(VI, '¿Marta Cruz? Espera… ¿No es ese el nombre que lleva meses repitiendo el loco este?', expresion='sorpresa'),
 L(P, '¿Cómo que repitiendo mi nombre?', expresion='sorpresa'),
 L(VI, 'Sí. Lleva una barbaridad de tiempo hablando de una tal Marta Cruz. Dice que tiene que encontrarla, que ha visto cosas y que hay alguien que la está buscando.'),
 L(VI, 'Viene prácticamente todos los días. Se pone a beber para intentar olvidar lo que vio. Al principio venía solo a tomarse algo, pero ahora acaba casi siempre como una cuba, hablando solo y diciendo que todo lo que vio le sigue persiguiéndolo.'),
 L(P, '¿Y por qué viene aquí?'), L(VI, 'Porque dice que cuando bebe consigue dejar de pensar en ello durante un rato. Pero hoy está más loco de la cuenta y está molestando a las chicas.'),
 L(VI, 'Yo no sé qué habrá visto, pero está completamente atormentado. Si quieres hablar con él, está dentro. A ver si contigo se calma un poco.', evento='flag:vigilante_ok;paso:s_loco')]
H['h_vig_2'] = [L(VI, 'Pasa, pasa. A ver si logras calmarlo.')]
H['h_vig_bloquea'] = [L(VI, '¡Eh, eh! No puedes pasar. Se está liando ahí dentro y no quiero que entre más gente.', expresion='enfado')]
H['h_vig_3'] = [L(VI, 'Ya no se oye tanto jaleo dentro. Gracias.')]
H['h_loco_1'] = [L(LO, 'No… no eres tú. Tú tampoco eres Marta Cruz…', expresion='serio'), L(P, 'Perdona. ¿Estás buscando a una mujer llamada Marta Cruz?'),
 L(LO, '¿Marta Cruz? ¿Has dicho Marta Cruz?', expresion='sorpresa'), L(P, 'Sí. Soy yo.'), N('(El hombre se queda inmóvil unos segundos.)'),
 L(LO, '¡NO PUEDE SER! ¡POR FIN! ¡POR FIN TE HE ENCONTRADO!', expresion='sorpresa'), L(P, 'Tranquilo. ¿Qué quieres de mí?'),
 L(LO, '¡Tienes que escucharme! ¡No estoy loco! Bueno… eso dicen todos, pero yo sé lo que vi. ¡Llevo meses buscándote!', expresion='enfado'),
 L(LO, 'Todo empezó en Villa Kunterbunt. Era un día lluvioso y yo estaba tomándome un café, como cualquier otro día.'),
 L(LO, 'Iba a pedir la cuenta pero escuché un ruido. Venía de la puerta del fondo y sonaba como si alguien estuviera pidiendo auxilio. Me acerqué y miré por la rendija. De ahí salía una luz muy rara. No era la luz de una habitación normal.'),
 L(LO, 'No pude resistirme. Abrí la puerta.'),
 L(LO, 'Al otro lado había algo imposible. Un cielo de otro color, edificios que no se parecían a nada de aquí y personas que me miraban como si llevaran mucho tiempo esperándome.'),
 L(LO, 'Entonces apareció un chico. Se acercó a mí, me agarró del brazo y me dijo: «Tú no deberías estar aquí».'),
 L(LO, 'Yo estaba muerto de miedo. Y entonces me dijo algo que todavía escucho cuando cierro los ojos: «Marta Cruz ha cometido un error. Tienes que encontrarla. Ella es la única que puede arreglarlo».'),
 L(LO, 'Yo no sabía quién eras. Le pregunté qué había hecho Marta Cruz, pero no me contestó. Solo repetía que tenía que encontrarte.'),
 L(LO, 'De pronto entró alguien corriendo en la cafetería. «¡Eh! ¿Pero qué haces? ¡Aparta de ahí! ¡No ves que ahí no se puede!», me gritó.', expresion='enfado'),
 L(LO, 'Me sacó de allí y cerró la puerta. Me dijo que no volviera a acercarme nunca más.'),
 L(P, '¿Y después qué pasó?'),
 L(LO, 'Desde aquella noche no he vuelto a ser el mismo. Al principio pensé que había sido una pesadilla. Pero empecé a soñar con aquel lugar todas las noches.'),
 L(LO, 'Escuchaba las voces. Veía las caras. A veces me despertaba convencido de que alguien estaba al otro lado de mi habitación.'),
 L(LO, 'Empecé a beber para intentar olvidarlo. Venía aquí todos los días. Pensaba que, si me emborrachaba lo suficiente, dejaría de verlo en mi cabeza.'),
 L(LO, 'Pero no funciona. Nunca funciona. Cada noche vuelvo a estar allí.'), L(P, '¿Y por qué me buscabas a mí?'),
 L(LO, 'Porque aquel hombre dijo que tú habías hecho algo terrible. Que tú eras la única que podía arreglarlo. ¡Y que tenía que encontrarte!', expresion='sorpresa'),
 L(LO, 'Después de salir de Villa Kunterbunt tuve miedo de olvidarlo todo. El móvil se me quedó sin batería y no podía apuntar nada.'),
 L(LO, 'Así que escribí el nombre del hombre que me había sacado de allí en una pared. Quería recordar quién era por si algún día tenía que encontrarlo.'),
 L(P, '¿Qué nombre escribiste?'), L(LO, '¡No me acuerdo! ¡Ese es el problema! Sé que lo escribí en algún lugar de Baeza, por fuera, en una fachada, pero no recuerdo dónde. He buscado por todas partes.', expresion='enfado'),
 L(P, 'Y… ¿Qué tengo que buscar exactamente?'), L(LO, 'Un nombre. El nombre del hombre que cerró aquella puerta. ¡Tienes que encontrarlo! Él sabe lo que hay detrás.', evento='paso:s_pared')]
H['h_loco_pared'] = [L(LO, 'Un nombre, Marta. Está escrito por fuera, en alguna pared de Baeza: la Fuente de los Leones, la Catedral, el instituto o la fachada de abajo del Albacara. ¡Búscalo!', expresion='serio')]
H['h_loco_2'] = [L(P, 'He visto un garabato donde ponía Rogelio llave… ¿Es ese?'),
 L(LO, '¡SÍ! ¡Ya me acuerdo! ¡Se llamaba Rogelio, Rogelio Chicharro! Solía ir siempre a por un café antes de entrar a trabajar.', expresion='sorpresa'),
 L(P, 'Pero si a ese lo conozco yo, es el director de mi instituto.'),
 L(LO, 'Es un hombre mayor, calvo... ¿Le conoces? ¡Qué bien! Pues ve a ver si está en tu instituto y le pides la llave.', expresion='feliz', evento='paso:s_rogelio')]
H['h_loco_3'] = [L(LO, 'Gracias por escucharme, Marta. Esta noche… quizá duerma.', expresion='feliz')]
H['h_chica_a'] = [L('chica_a', 'Este señor lleva un rato preguntándonos si somos Marta no-sé-qué. Qué mal rollo…')]
H['h_chica_c'] = [L('chica_c', 'Llevamos un buen rato aquí y el señor no para de mirarnos. Yo solo quería ver las vistas.')]
H['h_chica_d'] = [L('chica_d', 'Si te dice que viajó en el tiempo, tú asiente y sonríe. Es lo que hemos hecho nosotras.')]
H['h_chica_b'] = [L('chica_b', '¿Tú eres Marta? ¡Pues llévatelo, por favor!')]
# ---- Misión 3
H['h_pared_vacia'] = [L(P, 'Garabatos, corazones, fechas… pero nada que se parezca a un nombre de hombre. Aquí no está.')]
H['h_pared_otra'] = [L(P, 'Una pared llena de pintadas. Con tantos garabatos, el nombre tiene que estar escondido entre ellos…')]
H['h_pared_ok'] = [L(P, 'Rogelio llave... Parece ser que es él.', evento='paso:s_loco2')]
# ---- Misión 4
H['h_rog_1'] = [L(P, 'Hola Rogelio. ¿Te acuerdas de mí?'), L(RO, 'Me suenas mucho pero ahora mismo no lo sé. ¿Quién pregunta?'), L(P, 'Soy Marta Cruz.'),
 L(RO, 'Claro que me acuerdo de ti Marta, eres la escritora que escribió su primer libro mientras estabas en este instituto. ¿Qué te trae por aquí? ¿Recordando buenos momentos?', expresion='feliz'),
 L(P, 'No quiero recordarlos, gracias. Estoy aquí porque he hablado con un hombre que dice haber visto cosas de otro mundo en Villa Kunterbunt. Dice que tú lo sacaste de una puerta y la cerraste con llave.'),
 L(RO, 'Así que aquel hombre sigue hablando de aquello…', expresion='serio'), L(P, '¿Qué había detrás de esa puerta?'),
 L(RO, 'No lo sé, pero sé que quien entra por esa puerta no vuelve a salir de esa habitación. Yo estaba cerca y conseguí apartarlo antes de que ocurriera algo peor. Hace tiempo me confiaron la llave porque los trabajadores de la cafetería no querían saber nada del tema.'),
 L(P, 'Entonces dame la llave.'), L(RO, 'Ya no la tengo.'), L(P, '¿Cómo que no?', expresion='sorpresa'),
 L(RO, 'La tuve durante mucho tiempo, pero empecé a vivir eventos paranormales. Escuchaba ruidos por la biblioteca, las luces parpadeaban y algunas noches tenía pesadillas por culpa de esa maldita llave.'),
 L(RO, 'Me asusté. No quería seguir siendo responsable de aquello. Así que decidí entregársela a alguien que pudiera custodiarla mejor.'),
 L(P, '¿A quién?'), L(RO, 'No te lo puedo decir, es un secreto.'),
 L(RO, 'Aunque mira, antes de que te vayas, necesito pedirte un favor.', expresion='feliz'), L(P, '¿Qué pasa?'),
 L(RO, 'Estoy harto de este instituto. Las instalaciones son pésimas y, por más que se lo pida al ayuntamiento, no hacen nada para reformarlas por culpa del patrimonio de los cojones.', expresion='enfado'),
 L(P, '¿Y qué puedo hacer yo? ¿Quieres que hable con el alcalde?'),
 L(RO, '¡Qué cojones! Estoy harto de hablar con altos cargos del ayuntamiento. ¡Quiero una demolición! ¡Una auténtica catástrofe cinematográfica! Siempre he querido ver este edificio convertido en una nube de humo.', expresion='enfado'),
 L(P, '¿Estás hablando en serio?', expresion='sorpresa'),
 L(RO, '¡Por supuesto! Pero nada de hacer daño a nadie. Tengo la llave del laboratorio, ¡Haremos pólvora casera! Pero... no podremos hacer la suficiente como para poder hacer volar el edificio completo...', expresion='feliz'),
 L(P, 'Pues entonces hagámoslo a lo grande: un buen montón en cada esquina del patio y que sea lo que Dios quiera.'),
 L(RO, '¡Esa es la actitud! ¿Seguro que no has estudiado ingeniería civil?', expresion='feliz'), L(P, 'No... solo llevo años mirando este edificio con muy malos ojos.'),
 L(RO, 'Escucha: nadie saldrá herido. A estas horas el edificio está vacío y yo me encargo de que siga así. Pero que se vea espectacular.'),
 L(RO, 'En el laboratorio hay tres sacos con los ingredientes: nitrato de potasio, carbón vegetal y azufre. Tráelos, échalos en el caldero y mézclalos como te salga del alma.', expresion='feliz'),
 L(P, '¿Y por qué no los coges tú?'), L(RO, 'Porque el director me ha prohibido volver a tocar ese caldero. Desde lo del año pasado. No preguntes.', expresion='serio'),
 L(P, 'No pienso preguntar.'),
 N('(Rogelio te abre la puerta del laboratorio, al fondo del patio. Dentro hay tres sacos que debes reunir y mezclar en el caldero.)', evento='paso:s_alquimia')]
H['h_rog_pide'] = [L(RO, 'La puerta del laboratorio está al fondo del patio. Tres sacos: nitrato de potasio, carbón vegetal y azufre. Los echas al caldero en el mismo orden en que los recojas, uno detrás de otro. Yo te espero aquí, que me tienen vigilado.', expresion='feliz'),
 L(P, '¿Y si me equivoco con el orden?'), L(RO, 'Entonces el caldero protesta y empiezas otra vez. Es un caldero con carácter. Los sacos están colocados en fila: ve cogiéndolos por orden.')]
H['h_rog_pide2'] = [L(RO, '¡Pólvora! ¡Qué bonita! Ahora espárcela por las cuatro esquinas del patio. Las flechas amarillas te dicen dónde. Cuando acabes, yo me encargo del resto.', expresion='feliz')]
H['h_rog_fin'] = [L(RO, 'Si vas a abrir esa puerta, asegúrate de estar preparada. La llave está en la Catedral, con el sacerdote.', expresion='serio')]
H['h_caldero_falta'] = [L(P, 'Aún me faltan sacos para el caldero. Rogelio dijo que son tres: nitrato de potasio, carbón vegetal y azufre. Están repartidos por el laboratorio.')]
H['h_lab_cerrado'] = [L(P, 'La puerta del laboratorio está cerrada con llave. Rogelio es quien la tiene.')]
H['h_esquinas_ok'] = [N('(Esparces la pólvora en la cuarta esquina. El patio entero huele a azufre.)'),
 L(RO, '¡Enciende la mecha y vámonos de aquí!', expresion='feliz', evento='explosion')]
H['h_rog_fuera'] = [L(RO, '¡MARAVILLOSO! ¡Por fin he visto cómo desaparecía este sitio!', expresion='feliz'),
 L(P, 'Me pitan los oídos… ¿Seguro que esto era buena idea?'),
 L(RO, 'La mejor que he tenido en años. Muchas gracias, Marta. Ahora te debo una.', expresion='feliz'),
 L(RO, 'La llave está en la Catedral. Se la entregué al sacerdote. Pero te advierto de una cosa: si vas a abrir esa puerta, asegúrate de estar preparada.', expresion='serio'),
 L(P, 'Lo estaré.'),
 L(RO, 'Y ahora, si me disculpas… ¡me voy corriendo antes de que llegue alguien con preguntas!', expresion='feliz', evento='paso:s_catedral;huir:rogelio_fuera')]
H['h_ruinas'] = [L(P, 'No queda nada que se pueda cruzar. Solo escombros, vigas rotas y polvo. Ya no hay vuelta atrás.')]
H['h_esquina1'] = [N('(Esparces un puñado de pólvora en la primera esquina.)'), L(RO, '¡Eso es! Una menos. Quedan tres.', expresion='feliz')]
H['h_esquina2'] = [N('(Esparces otro puñado en la segunda esquina.)'), L(RO, '¡Qué pulso! Eres una artista de la destrucción.', expresion='feliz')]
H['h_esquina3'] = [N('(Esparces el último puñado antes de la esquina final.)'), L(RO, '¡Solo una más! Me tiemblan las manos de la emoción.', expresion='feliz')]
# ---- Misión 5
H['h_sac_1'] = [L(SA, 'Buenos días. ¿En qué puedo ayudarte?'), L(P, 'Rogelio me ha dicho que usted tiene una llave que necesito.'), L(SA, '¿Qué llave?'),
 L(P, 'La de una puerta que hay en la cafetería Villa Kunterbunt.'), L(SA, '¿Y quién eres tú para querer abrirla?', expresion='serio'), L(P, 'Soy Marta Cruz.'),
 L(SA, 'Así que eres tú…', expresion='sorpresa'), L(P, '¿Me conoce?'),
 L(SA, 'No personalmente. Pero una chica vino y me habló de ti. Me dijo que algún día aparecería una mujer llamada Marta Cruz y que probablemente vendría buscando esta llave.'),
 L(P, '¿Una chica? ¿Quién?'), L(SA, 'No sé decirte, porque no sé si lo he soñado o pasó de verdad, pero me acuerdo que tenía el pelo negro y unos ojos grandes y desafiantes.'),
 L(P, 'Mmm... Me suena pero no sé de qué.'),
 N('(El sacerdote saca una llave dorada y se la entrega.)', antes='dar:llave'),
 L(SA, 'Toma. Si decides cruzar, ten cuidado. No sabemos lo que puede haber ahí detrás.', evento='paso:s_puerta')]
H['h_sac_2'] = [L(SA, 'Que Dios te acompañe, Marta. Ten mucho cuidado al otro lado de esa puerta.')]
H['h_sac_antes'] = [L(SA, 'Buenos días. Esta es la casa de todos, ponte cómoda.')]
# ---- Misión 6
H['h_puerta_sin'] = [L(P, 'La puerta del fondo está cerrada con un candado. Necesito la llave.')]
H['h_puerta_fin'] = [L(P, 'La puerta sigue abierta. Una luz extraña sale del portal… Pero el capítulo 2 aún no está disponible.')]
H['h_tren'] = [P_('El trenecito turístico de Baeza, aparcado. Un cartel anuncia la presentación de un libro: «Todo tiene un precio», de Marta Cruz. ¡Esa soy yo!'), P_('Otro cartel dice ADRICECE, y el último: «¿Buscas la llave? Nosotros te la duplicamos por 8€». Qué oportuno…')]
H['h_lab_almacen'] = [L(P, 'Otra puerta del laboratorio. Está cerrada: seguro que es el almacén del material.')]
H['h_lab_pizarra'] = [L(P, 'La pizarra está llena de fórmulas, flechas y un dibujo de un caldero con cara de enfadado. Debajo, con letra de Rogelio: «NO TOCAR. NI SIQUIERA MIRAR».')]
H['h_lab_poster'] = [L(P, 'Un póster de la tabla periódica. Alguien ha tachado un elemento y ha escrito al lado «ya no me cae bien».')]
H['h_lab_matraces'] = [L(P, 'Estantes llenos de matraces de colores. Ninguno tiene etiqueta. Mejor no probar ninguno.')]
H['h_lab_botiquin'] = [L(P, 'Un botiquín. Por si Rogelio se emociona demasiado.')]
H['h_lab_extintor'] = [L(P, 'Un extintor. Muy tranquilizador, teniendo en cuenta quién manda en este laboratorio.')]
H['h_lab_aparatos'] = [L(P, 'Aparatos de laboratorio de los que prefiero no saber el nombre. Alguno hace un zumbido muy sospechoso.')]
H['h_lab_ordenador'] = [L(P, 'Un ordenador de los de antes. En la pantalla pone: «¿Seguro que quieres apagar? (No)».')]
H['h_lab_planta'] = [L(P, 'La única cosa viva del laboratorio. Parece que Rogelio sí que la riega.')]
H['h_puerta_cierre'] = [L(P, 'Ahí está… otro mundo.', expresion='sorpresa')]
json.dump(H, open(os.path.join(D, 'historia_dialogos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(H), 'conversaciones')
