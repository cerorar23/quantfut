-- 0008: horario efectivo de un partido para el sellado (G-tiempo) (19-nov-2026; aplicado a produccion el 3-dic-2026).
--
-- PROBLEMA. 0006 comparaba el momento de sellar con min(inicio_programado_utc): el horario MAS ANTIGUO que se hubiera registrado.
-- PropLine publica primero una hora provisional y luego la mueve (en produccion, 210 de 308 partidos tuvieron mas de un horario,
-- 13,6 h de media). En cuanto pasaba la hora provisional el sellado se rechazaba para siempre, aunque el partido no hubiera empezado.
--
-- REGLA. Un horario POSTERIOR solo cuenta si se recibio ANTES de que llegara el horario vigente: un aplazamiento anunciado con
-- antelacion. Si llega despues, el partido ya pudo haber empezado a la hora anterior y no hay forma de saberlo: se conserva el
-- horario anterior y el sellado sigue rechazado. Un horario ANTERIOR siempre cuenta (es el caso estricto, como antes).
-- Se recorren los horarios por orden de recepcion (programa_id desempata). Con un solo horario, o solo horarios cada vez mas
-- tempranos, el resultado es el mismo min() de 0006: ningun sello existente cambia de validez y la guarda NUNCA es mas laxa
-- que antes salvo en aplazamientos conocidos antes de que empezara el partido.
--
-- La huella de los sellos no cambia: el cuerpo de tenis.sellar_pronostico es identico al de 0006 salvo la comprobacion de horario.

CREATE OR REPLACE FUNCTION tenis.inicio_efectivo(p_partido_id BIGINT) RETURNS TIMESTAMPTZ
LANGUAGE plpgsql STABLE SET search_path = tenis, pg_temp AS $$
DECLARE
    r         RECORD;
    v_actual  TIMESTAMPTZ;
BEGIN
    FOR r IN SELECT inicio_programado_utc AS inicio, recibido_en
             FROM tenis.programa
             WHERE partido_id = p_partido_id AND inicio_programado_utc IS NOT NULL
             ORDER BY recibido_en, programa_id
    LOOP
        IF v_actual IS NULL THEN
            v_actual := r.inicio;                       -- primer horario conocido
        ELSIF r.inicio <= v_actual THEN
            v_actual := r.inicio;                       -- mas temprano o igual: siempre (lado estricto)
        ELSIF r.recibido_en < v_actual THEN
            v_actual := r.inicio;                       -- aplazamiento anunciado antes de que llegara el horario vigente
        END IF;                                         -- si no: llego tarde, el horario vigente se mantiene
    END LOOP;
    RETURN v_actual;
END $$;

CREATE OR REPLACE FUNCTION tenis.sellar_pronostico(
    p_partido_id       BIGINT,
    p_version_modelo   TEXT,
    p_version_datos    TEXT,
    p_corte            TIMESTAMPTZ,
    p_entradas         JSONB,
    p_distribucion     JSONB,
    p_referencia       JSONB DEFAULT '{}'::jsonb
) RETURNS TEXT
LANGUAGE plpgsql SECURITY DEFINER SET search_path = tenis, pg_temp AS $$
DECLARE
    v_inicio      TIMESTAMPTZ;
    v_sin_inicio  BIGINT;
    v_previo      TEXT;
    v_sellado     TIMESTAMPTZ;
    v_canon       TEXT;
    v_hash        TEXT;
BEGIN
    PERFORM pg_advisory_xact_lock(hashtext('tenis.pronostico'));
    v_sellado := clock_timestamp();

    IF p_corte > v_sellado THEN
        RAISE EXCEPTION 'corte posterior al sellado: no se sella con datos del futuro';
    END IF;

    v_inicio := tenis.inicio_efectivo(p_partido_id);
    SELECT count(*) FILTER (WHERE inicio_programado_utc IS NULL) INTO v_sin_inicio
    FROM tenis.programa WHERE partido_id = p_partido_id;

    IF v_inicio IS NULL OR v_sin_inicio > 0 THEN
        RAISE EXCEPTION 'partido % sin inicio programado conocido: no se sella', p_partido_id;
    END IF;
    IF v_sellado >= v_inicio THEN
        RAISE EXCEPTION 'sellado tardio del partido %: el inicio programado ya llego', p_partido_id;
    END IF;

    SELECT hash INTO v_previo FROM tenis.pronostico ORDER BY pronostico_id DESC LIMIT 1;
    v_previo := coalesce(v_previo, repeat('0', 64));

    v_canon := tenis.json_canonico(jsonb_build_array(
        p_partido_id, p_version_modelo, p_version_datos,
        to_char(p_corte AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.US"Z"'),
        to_char(v_sellado AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.US"Z"'),
        p_entradas, p_distribucion, p_referencia, v_previo));
    v_hash := encode(sha256(convert_to(v_canon, 'UTF8')), 'hex');

    INSERT INTO tenis.pronostico (partido_id, version_modelo, version_datos, corte, sellado_en,
                                  entradas, distribucion, referencia_mercado, hash_previo, hash)
    VALUES (p_partido_id, p_version_modelo, p_version_datos, p_corte, v_sellado,
            p_entradas, p_distribucion, p_referencia, v_previo, v_hash);
    RETURN v_hash;
END $$;

REVOKE ALL ON FUNCTION tenis.inicio_efectivo(BIGINT) FROM PUBLIC;
DO $$
BEGIN
    IF (SELECT count(*) FROM pg_roles
        WHERE rolname IN ('tenis_captura', 'tenis_motor', 'tenis_api', 'tenis_lectura')) = 4 THEN
        GRANT EXECUTE ON FUNCTION tenis.inicio_efectivo(BIGINT) TO tenis_motor, tenis_api, tenis_lectura;
    ELSE
        RAISE NOTICE 'roles tenis_* ausentes: se omite el GRANT de 0008';
    END IF;
END $$;
