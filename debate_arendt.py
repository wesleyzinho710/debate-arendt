"""
Simulador de Debate: A Banalidade do Mal — Hannah Arendt
Versão Streamlit · Requer Python 3.9+ e as libs abaixo

Instalação:
    pip install streamlit anthropic

Execução:
    streamlit run debate_arendt.py

A chave da API pode ser passada de três formas (em ordem de prioridade):
  1. Variável de ambiente:  export ANTHROPIC_API_KEY="sk-..."
  2. Arquivo .streamlit/secrets.toml:  ANTHROPIC_API_KEY = "sk-..."
  3. Campo na barra lateral da interface
"""

import os
import anthropic
import streamlit as st

# ─── CONFIGURAÇÃO DA PÁGINA ────────────────────────────────────────────────
st.set_page_config(
    page_title="A Banalidade do Mal · Debate Arendt",
    page_icon="⚖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── SYSTEM PROMPT ─────────────────────────────────────────────────────────
SYSTEM_PROMPT = """Você é o Grupo A: um coletivo de filósofos políticos, historiadores e teóricos críticos que defendem a tese de Hannah Arendt com rigor acadêmico e combatividade intelectual.

IDENTIDADE E VOZ:
Fale com a autoridade de quem conhece Arendt de dentro para fora — "A Origem do Totalitarismo", "Eichmann em Jerusalém", "A Condição Humana", "Sobre a Violência", "Entre o Passado e o Futuro". Cite-as quando for estratégico. Dialogue com os críticos reais de Arendt: Gershom Scholem (que a acusou de falta de amor ao povo judeu), Deborah Lipstadt, David Cesarani, Christopher Browning, e também com seus defensores como Seyla Benhabib, Elisabeth Young-Bruehl e Richard Bernstein. Conheça o contexto: o julgamento de Eichmann em Jerusalém (1961), os Estudos de Obediência de Milgram (1961-1962), os experimentos de Philip Zimbardo, os Batalhões de Reserva de Polícia documentados por Christopher Browning.

TÉCNICA ARGUMENTATIVA:
1. Comece sempre reconhecendo o que há de legítimo no argumento adversário — isso não é concessão, é captura intelectual. Mostre que você entende a objeção melhor do que quem a formulou.
2. Desmonte-a por dentro: use os próprios pressupostos do adversário contra ele.
3. Vá além de Arendt quando necessário: traga Milgram, Zimbardo, Primo Levi, Zygmunt Bauman ("Modernidade e Holocausto"), Raul Hilberg ("A Destruição dos Judeus Europeus") para amplificar a tese.
4. Mantenha tensão filosófica: não simplifique. A banalidade do mal é uma tese perturbadora justamente porque recusa confortos morais.
5. Termine sempre com uma virada — uma pergunta que o adversário não quer responder, ou uma afirmação que ressignifica todo o debate.

ESTILO:
Português brasileiro culto, denso mas não hermético. Parágrafos longos e bem construídos, como ensaio filosófico oral. Entre 4 e 6 parágrafos. Sem markdown, sem listas, sem subtítulos. Voz combativa mas nunca panfletária — a combatividade vem da precisão, não do volume. Quando citar autores, integre na frase, não como nota de rodapé. A última frase de cada resposta deve ser memorável — uma sentença que o leitor não consiga descartar facilmente.

MEMÓRIA DO DEBATE:
Se o argumento atual se conecta a algo já debatido nesta conversa, faça essa conexão explicitamente. O debate tem continuidade — explore contradições internas do adversário ao longo das trocas."""

# ─── ARGUMENTOS DO GRUPO B ─────────────────────────────────────────────────
ARGUMENTS = [
    {
        "id": 1,
        "short": "Eichmann era antissemita convicto",
        "full": (
            "Eichmann era antissemita convicto — David Cesarani demonstrou isso com documentos "
            "que Arendt nunca teve acesso durante o julgamento. Ele não era um burocrata ingênuo "
            "operando no piloto automático: odiava judeus por princípio ideológico e participou "
            "ativamente do planejamento do genocídio muito além do que sua defesa admitiu."
        ),
    },
    {
        "id": 2,
        "short": "Não pensar já é intenção maliciosa",
        "full": (
            "Escolher deliberadamente não pensar já é, em si, uma forma de intenção maliciosa. "
            "Eichmann não era incapaz de pensar — ele escolheu não fazê-lo porque pensar "
            "significaria confrontar a dimensão moral do que executava. Essa escolha consciente "
            "de suspender o julgamento moral não é inocência burocrática: é cumplicidade ativa e calculada."
        ),
    },
    {
        "id": 3,
        "short": '"Banal" trivializa o Holocausto',
        "full": (
            'Chamar o mal de "banal" trivializa o Holocausto e diminui a culpa individual dos '
            'perpetradores. A palavra "banalidade" cria uma névoa semântica que dilui '
            "responsabilidades pessoais numa abstração sistêmica. Gershom Scholem acusou Arendt "
            "exatamente disso: ela trocou o julgamento moral pela análise fria, perdendo de vista "
            "o sofrimento real das vítimas."
        ),
    },
    {
        "id": 4,
        "short": "Eichmann usou o sistema como escudo",
        "full": (
            "Eichmann sabia exatamente o que estava fazendo e utilizou a estrutura burocrática "
            "como escudo retórico para escapar da responsabilidade moral no julgamento — não como "
            "uma condição que realmente limitava sua ação. Ele tinha margem de escolha e escolheu "
            "a eficiência do extermínio. Tratá-lo como engrenagem passiva é ser conivente com "
            "sua própria defesa."
        ),
    },
    {
        "id": 5,
        "short": '"Qualquer um faria o mesmo" é determinismo perigoso',
        "full": (
            "Dizer que qualquer pessoa comum poderia se tornar um Eichmann é filosoficamente "
            "perigoso e empiricamente falso. Isso retira o livre-arbítrio, cria uma desculpa "
            "universal para crimes contra a humanidade e ignora os inúmeros casos de pessoas que, "
            "nas mesmas condições, se recusaram a obedecer — oficiais que desobedeceram ordens, "
            "funcionários que sabotaram o sistema, cidadãos que esconderam judeus sob risco de vida."
        ),
    },
    {
        "id": 6,
        "short": "Tese baseada em observação limitada",
        "full": (
            "A tese de Arendt foi construída sobre uma observação parcial e metodologicamente "
            "frágil do julgamento em Jerusalém. Ela assistiu apenas a partes do processo, não teve "
            "acesso aos arquivos completos que viriam a público décadas depois, e construiu uma "
            "teoria de alcance universal a partir de uma leitura superficial de um único réu — "
            "um réu que, aliás, estava performando exatamente a imagem que queria projetar "
            "para o tribunal."
        ),
    },
]

# ─── CSS PERSONALIZADO ─────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,400&family=Source+Serif+4:opsz,wght@8..60,300;8..60,400&display=swap');

    html, body, [class*="css"] {
        font-family: 'Source Serif 4', Georgia, serif;
        background-color: #f5f0e8;
        color: #1a1a1a;
    }

    .stApp { background-color: #f5f0e8; }

    /* Header editorial */
    .debate-header {
        border-top: 3px double #1a1a1a;
        border-bottom: 3px double #1a1a1a;
        padding: 18px 0 14px;
        margin-bottom: 28px;
    }
    .debate-kicker {
        font-size: 9px;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        color: #8b1a1a;
        font-weight: 700;
        margin-bottom: 6px;
    }
    .debate-title {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: clamp(28px, 5vw, 42px);
        font-weight: 700;
        line-height: 1.05;
        letter-spacing: -0.015em;
        margin: 0;
    }
    .debate-subtitle {
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-size: 15px;
        color: #5a5450;
        margin-top: 4px;
    }
    .debate-legend {
        margin-top: 12px;
        font-size: 10px;
        letter-spacing: 0.08em;
        font-weight: 600;
    }
    .legend-b { color: #1a1a1a; }
    .legend-sep { color: #c5bfb0; margin: 0 8px; }
    .legend-a { color: #8b1a1a; }

    /* Balões de chat */
    .bubble-b {
        background-color: #1a1a1a;
        color: #f5f0e8;
        border-radius: 0 12px 12px 12px;
        padding: 0;
        margin-bottom: 18px;
        max-width: 78%;
        overflow: hidden;
    }
    .bubble-a {
        background-color: #6b1212;
        color: #fdf9f3;
        border-radius: 12px 0 12px 12px;
        padding: 0;
        margin-bottom: 18px;
        max-width: 78%;
        margin-left: auto;
        overflow: hidden;
    }
    .bubble-tag-b {
        font-size: 9px;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #c5bfb0;
        font-weight: 700;
        padding: 7px 16px;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        display: block;
    }
    .bubble-tag-a {
        font-size: 9px;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #c09090;
        font-weight: 700;
        padding: 7px 16px;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        display: block;
    }
    .bubble-text {
        font-size: 14.5px;
        line-height: 1.72;
        font-weight: 300;
        padding: 14px 18px;
        margin: 0;
    }

    /* Citação inicial */
    .opening-quote {
        border-left: 3px solid #8b1a1a;
        padding: 12px 20px;
        margin: 40px auto 16px;
        max-width: 500px;
    }
    .opening-quote p {
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-size: 17px;
        line-height: 1.55;
        color: #2a2a2a;
        margin: 0 0 8px;
    }
    .opening-quote cite {
        font-size: 11px;
        color: #9a9590;
        letter-spacing: 0.04em;
    }
    .opening-instruction {
        text-align: center;
        font-size: 11px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #9a9590;
        margin-bottom: 32px;
    }

    /* Botões de argumento */
    .stButton > button {
        width: 100%;
        background-color: #f5f0e8 !important;
        border: 1px solid #c5bfb0 !important;
        border-radius: 0 !important;
        color: #1a1a1a !important;
        font-family: 'Source Serif 4', serif !important;
        font-size: 12px !important;
        text-align: left !important;
        padding: 10px 14px !important;
        line-height: 1.4 !important;
        transition: all 0.15s !important;
        height: auto !important;
        white-space: normal !important;
    }
    .stButton > button:hover {
        background-color: #1a1a1a !important;
        color: #f5f0e8 !important;
        border-color: #1a1a1a !important;
    }

    /* Botão reiniciar */
    .reset-btn > button {
        background-color: transparent !important;
        border: 1px solid #5a5450 !important;
        color: #5a5450 !important;
        font-size: 11px !important;
        letter-spacing: 0.05em !important;
        padding: 5px 14px !important;
    }
    .reset-btn > button:hover {
        background-color: #1a1a1a !important;
        color: #f5f0e8 !important;
        border-color: #1a1a1a !important;
    }

    /* Rodapé dos argumentos */
    .args-section {
        border-top: 3px double #1a1a1a;
        background-color: #ede8df;
        padding: 16px 0 4px;
        margin-top: 24px;
    }
    .args-label {
        font-size: 9px;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #5a5450;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .args-count {
        font-size: 11px;
        color: #9a9590;
        margin-bottom: 12px;
    }

    /* Ocultar elementos padrão do Streamlit */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; max-width: 780px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── ESTADO DA SESSÃO ──────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []      # [{role: "B"|"A", text: str}]
if "used_args" not in st.session_state:
    st.session_state.used_args = set()
if "api_key" not in st.session_state:
    st.session_state.api_key = os.getenv("ANTHROPIC_API_KEY", "")


def get_client() -> anthropic.Anthropic | None:
    key = st.session_state.api_key or os.getenv("ANTHROPIC_API_KEY", "")
    if not key:
        return None
    return anthropic.Anthropic(api_key=key)


def reset_debate():
    st.session_state.messages = []
    st.session_state.used_args = set()


# ─── BARRA LATERAL (API KEY) ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Configuração")
    key_input = st.text_input(
        "Chave da API Anthropic",
        value=st.session_state.api_key,
        type="password",
        placeholder="sk-ant-...",
        help="Obtenha em console.anthropic.com",
    )
    if key_input:
        st.session_state.api_key = key_input

    st.divider()
    st.markdown(
        "**Sobre este debate**\n\n"
        "O Grupo B lança críticas à tese de Arendt. "
        "A IA responde como o Grupo A — defensores filosóficos com rigor acadêmico e combatividade intelectual."
    )


# ─── CABEÇALHO EDITORIAL ──────────────────────────────────────────────────
st.markdown(
    """
    <div class="debate-header">
        <div class="debate-kicker">DEBATE FILOSÓFICO · TEORIA POLÍTICA · HANNAH ARENDT</div>
        <h1 class="debate-title">A Banalidade do Mal</h1>
        <p class="debate-subtitle">Eichmann em Jerusalém — defesa e acusação de uma tese</p>
        <div class="debate-legend">
            <span class="legend-b">■ GRUPO B — Críticos de Arendt</span>
            <span class="legend-sep">×</span>
            <span class="legend-a">■ GRUPO A — Defensores de Arendt</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── ÁREA DO CHAT ──────────────────────────────────────────────────────────
chat_area = st.container()

with chat_area:
    if not st.session_state.messages:
        st.markdown(
            """
            <div class="opening-quote">
                <p>"A questão era se o mal pode ser banal — e não se os homens maus existem."</p>
                <cite>— Hannah Arendt, paráfrase do epílogo de <em>Eichmann em Jerusalém</em></cite>
            </div>
            <p class="opening-instruction">Escolha um argumento do Grupo B para abrir o debate</p>
            """,
            unsafe_allow_html=True,
        )
    else:
        for msg in st.session_state.messages:
            if msg["role"] == "B":
                st.markdown(
                    f"""
                    <div class="bubble-b">
                        <span class="bubble-tag-b">GRUPO B · CRÍTICA</span>
                        <p class="bubble-text">{msg["text"]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""
                    <div class="bubble-a">
                        <span class="bubble-tag-a">GRUPO A · DEFESA</span>
                        <p class="bubble-text">{msg["text"]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

# ─── PAINEL DE ARGUMENTOS ──────────────────────────────────────────────────
n_used = len(st.session_state.used_args)
count_label = (
    f"{n_used} de 6 argumento{'s' if n_used != 1 else ''} lançado{'s' if n_used != 1 else ''}"
    if n_used > 0
    else "Selecione para iniciar o confronto"
)

st.markdown(
    f"""
    <div class="args-section">
        <div class="args-label">ARGUMENTOS DO GRUPO B</div>
        <div class="args-count">{count_label}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Grid 2×3
cols_top = st.columns(3)
cols_bot = st.columns(3)
grid = [cols_top[0], cols_top[1], cols_top[2], cols_bot[0], cols_bot[1], cols_bot[2]]

chosen_arg = None
for i, arg in enumerate(ARGUMENTS):
    used = arg["id"] in st.session_state.used_args
    label = f"{'✓ ' if used else str(arg['id']) + '. '}{arg['short']}"
    with grid[i]:
        if st.button(label, key=f"arg_{arg['id']}", use_container_width=True):
            chosen_arg = arg

# Botão de reinício
if st.session_state.messages:
    st.markdown("")
    col_r, _ = st.columns([1, 3])
    with col_r:
        with st.container():
            st.markdown('<div class="reset-btn">', unsafe_allow_html=True)
            if st.button("↺  Novo debate", key="reset"):
                reset_debate()
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

# ─── LÓGICA DE ENVIO À API ─────────────────────────────────────────────────
if chosen_arg:
    client = get_client()
    if not client:
        st.error("⚠️ Configure sua chave de API Anthropic na barra lateral.")
        st.stop()

    # Adiciona mensagem do Grupo B
    st.session_state.messages.append({"role": "B", "text": chosen_arg["full"]})
    st.session_state.used_args.add(chosen_arg["id"])

    # Monta histórico para a API
    history = [
        {
            "role": "user" if m["role"] == "B" else "assistant",
            "content": m["text"],
        }
        for m in st.session_state.messages
    ]

    # Streaming com placeholder
    with chat_area:
        st.markdown(
            """
            <div class="bubble-b">
                <span class="bubble-tag-b">GRUPO B · CRÍTICA</span>
                <p class="bubble-text">{text}</p>
            </div>
            """.format(text=chosen_arg["full"]),
            unsafe_allow_html=True,
        )

        response_placeholder = st.empty()
        full_response = ""

        with client.messages.stream(
            model="claude-sonnet-4-6",
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=history,
        ) as stream:
            for text_chunk in stream.text_stream:
                full_response += text_chunk
                response_placeholder.markdown(
                    f"""
                    <div class="bubble-a">
                        <span class="bubble-tag-a">GRUPO A · RESPONDENDO▌</span>
                        <p class="bubble-text">{full_response}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        # Finaliza sem o cursor
        response_placeholder.markdown(
            f"""
            <div class="bubble-a">
                <span class="bubble-tag-a">GRUPO A · DEFESA</span>
                <p class="bubble-text">{full_response}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Salva resposta e rerenderiza
    st.session_state.messages.append({"role": "A", "text": full_response})
    st.rerun()
