class UniformModel:
    """Modelo de datos con las especificaciones y prendas oficiales del uniforme de la Red CIRCA."""

    @staticmethod
    def get_all_uniforms():
        return [
            {
                'id': 'uniforme-varon',
                'name': 'Uniforme Oficial de Diario y Gala — Varones',
                'category': 'Formal / Cívico y Diario',
                'gender_target': 'Varones',
                'levels': 'Primaria y Secundaria',
                'badge_color': 'verde',
                'image': 'img/uniforms/uniforme_varon.png',
                'description': 'Indumentaria reglamentaria para ceremonias cívicas, actividades académicas diarias y actos litúrgicos en los colegios CIRCA.',
                'pieces': [
                    'Cardigan / Chompa tejida verde botella con escote en V, botones frontales y ribetes amarillo y blanco en cuello, cartera y puños.',
                    'Escudo institucional oficial de CIRCA bordado en el pecho izquierdo.',
                    'Camisa blanca de manga larga con cuello camisero formal.',
                    'Corbata verde institucional de tela lisa.',
                    'Pantalón plomo oscuro reglamentario de corte recto clásico de vestir.',
                    'Sombrero tipo pescador verde con cinta amarilla y escudo CIRCA bordado (obligatorio para protección de radiación solar en Arequipa).',
                    'Correa de cuero negro y zapatos colegiales negros lustrados.'
                ],
                'highlights': [
                    'Identidad histórica de los Círculos Católicos de Arequipa.',
                    'Diseño sobrio, elegante y con materiales térmicos aptos para el clima arequipeño.',
                    'Uso obligatorio en formaciones de los días lunes y desfiles escolares.'
                ]
            },
            {
                'id': 'uniforme-mujer',
                'name': 'Uniforme Oficial de Diario y Gala — Mujeres',
                'category': 'Formal / Cívico y Diario',
                'gender_target': 'Mujeres',
                'levels': 'Primaria y Secundaria',
                'badge_color': 'verde',
                'image': 'img/uniforms/uniforme_mujer.png',
                'description': 'Uniforme reglamentario para las estudiantes de la Red CIRCA, caracterizado por su falda a cuadros y su chompa verde institucional.',
                'pieces': [
                    'Cardigan / Chompa de lana verde botella con cuello en V, ribetes blanco y amarillo y botones frontales.',
                    'Insignia / Escudo oficial de CIRCA bordado en el pecho izquierdo con la Santa Cruz y el orbe.',
                    'Falda escolar tableada / plisada a cuadros con diseño escocés en tonos verde bosque y plomo claro (largo debajo de la rodilla).',
                    'Blusa blanca formal de manga larga o corta.',
                    'Corbata o corbatín verde institucional.',
                    'Sombrero institucional verde con cinta amarilla y logo CIRCA.',
                    'Medias escolares plomas o verde botella y zapatos colegiales negros con pasador o trabilla.'
                ],
                'highlights': [
                    'Falda plisada con tela de alta durabilidad y pliegues firmes.',
                    'Chompa con acabados reforzados y escudo bordado de alta resolución.',
                    'Uniformidad y presentación impecable en ceremonias y aulas.'
                ]
            },
            {
                'id': 'buzo-unisex',
                'name': 'Buzo Deportivo Institucional CIRCA (Unisex)',
                'category': 'Educación Física y Deportes',
                'gender_target': 'Unisex (Estudiantes Varones y Mujeres)',
                'levels': 'Inicial, Primaria y Secundaria (Todos los niveles)',
                'badge_color': 'amarillo',
                'image': 'img/uniforms/buzo_unisex.png',
                'description': 'Indumentaria deportiva oficial y UNISEX para todos los estudiantes de los colegios CIRCA en Alto Selva Alegre.',
                'pieces': [
                    'Casaca deportiva con cierre completo, cuello alto y vivos amarillos en los hombros/mangas.',
                    'Escudo oficial de CIRCA estampado/bordado a la altura del pecho.',
                    'Pantalón de buzo deportivo a juego con pretina elástica y franja lateral amarilla.',
                    'Polo interior de algodón blanco con cuello redondo o cuello camisero.',
                    'Sombrero deportivo protector verde con franja amarilla y logo CIRCA (protección UV indispensable para educación física).',
                    'Zapatillas deportivas blancas con medias deportivas blancas.'
                ],
                'highlights': [
                    'Modelo 100% UNISEX válido para niños y niñas de todos los grados.',
                    'Tela deportiva respirable, flexible y de máxima durabilidad para entrenamientos.',
                    'Colores representativos que identifican el espíritu deportivo de CIRCA en Arequipa.'
                ]
            }
        ]

    @staticmethod
    def get_authorized_stores():
        """Puntos sugeridos de confección autorizada en Arequipa y Selva Alegre."""
        return [
            {
                'name': 'Confecciones Marianas ASA',
                'location': 'Av. Obrera cuadra 4, Alto Selva Alegre (Frente a la parroquia)',
                'phone': '959-112233',
                'notes': 'Disponibilidad del buzo unisex, cardigan verde con ribetes y falda a cuadros reglamentaria.'
            },
            {
                'name': 'Bordaduría y Uniformes Don Pozzo',
                'location': 'Calle San Juan de Dios 318, Centro Histórico de Arequipa',
                'phone': '958-445566',
                'notes': 'Venta de sombreros protectores CIRCA, chompas tejidas y escudos bordados oficiales.'
            },
            {
                'name': 'Taller Textil Independencia',
                'location': 'Av. Atlántida 390 (a media cuadra de I.E. San Martín de Porres)',
                'phone': '954-778899',
                'notes': 'Especialistas en faldas a cuadros, pantalones plomos de vestir y buzos deportivos CIRCA.'
            }
        ]
