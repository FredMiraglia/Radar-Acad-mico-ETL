import hashlib
import os
import tempfile
from datetime import datetime
import pandas as pd
import streamlit as st

# ==============================================================================
# 1. CONFIGURAÇÃO E CONSTANTES
# ==============================================================================
st.set_page_config(
    page_title="Censo Discente Institucional | ETL & Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

ARQUIVO_EXCEL = "base_alunos_institucional.xlsx"
SENHA_ADMIN = os.getenv("SENHA_ADMIN_CENSO", "admin123")
SALT_LGPD = os.getenv("SALT_LGPD_CENSO", "CENSO_IES_SALT_2026")

OPCOES = {
    "curso_turno": [
        "Selecione...",
        "Administração - Noturno",
        "Direito - Noturno",
        "Enfermagem - Noturno",
        "Pedagogia - Noturno",
        "Psicologia - Noturno",
    ],
    "faixa_etaria": [
        "Selecione...",
        "Menos de 18 anos",
        "18 a 21 anos",
        "22 a 25 anos",
        "26 a 30 anos",
        "31 a 40 anos",
        "Acima de 40 anos",
    ],
    "cor_raca": [
        "Selecione...",
        "Branca",
        "Preta",
        "Parda",
        "Amarela",
        "Indígena",
        "Prefiro não responder",
    ],
    "estado_civil": [
        "Selecione...",
        "Solteiro(a) sem filhos",
        "Solteiro(a) com filhos",
        "Casado(a)/União Estável sem filhos",
        "Casado(a)/União Estável com filhos",
    ],
    "transporte": [
        "Selecione...",
        "Transporte público (ônibus/metrô/trem)",
        "Carro próprio ou de familiares",
        "Moto própria",
        "Aplicativo de transporte ou carona",
        "A pé ou bicicleta",
        "Não se aplica (EAD)",
    ],
    "pcd": [
        "Selecione...",
        "Não",
        "Sim — Física/Motora",
        "Sim — Visual",
        "Sim — Auditiva",
        "Sim — Intelectual ou Neurodivergência",
    ],
    "canal_aquisicao": [
        "Selecione...",
        "Redes sociais (anúncios patrocinados)",
        "Redes sociais (perfil / postagens orgânicas)",
        "YouTube / TikTok",
        "Pesquisa no Google",
        "Indicação de amigos, família ou professores",
        "Mídia local / Ações externas / Visitas",
    ],
    "motivos_escolha": [
        "Mensalidade, bolsas ou descontos",
        "Localização e facilidade de acesso",
        "Grade curricular e proposta do curso",
        "Infraestrutura e laboratórios",
        "Horário das aulas compatível com a rotina",
        "Atendimento no processo de matrícula",
    ],
    "concorrencia": [
        "Selecione...",
        "Não, foi minha única opção",
        "Sim, em faculdades particulares da região",
        "Sim, em universidades públicas",
        "Sim, em polos EAD de grandes redes",
    ],
    "atrito_matricula": [
        "Selecione...",
        "Nenhum, processo tranquilo",
        "Dúvidas sobre parcelas ou taxas",
        "Dificuldade com documentos ou sistema",
        "Insegurança com a instituição",
        "Demora no retorno do atendimento",
    ],
    "situacao_trabalho": [
        "Selecione...",
        "Não trabalha e não procura emprego",
        "Não trabalha, mas busca emprego ou estágio",
        "Trabalha com carteira assinada (CLT) ou serviço público",
        "Trabalha por conta própria / autônomo / informal",
        "Estágio ou jovem aprendiz",
    ],
    "responsavel_financeiro": [
        "Selecione...",
        "O próprio aluno(a)",
        "Pais ou familiares",
        "Dividido entre aluno(a) e família",
        "Empresa / convênio",
        "Bolsa integral (100%)",
    ],
    "renda_familiar": [
        "Selecione...",
        "Até 1,5 salário mínimo",
        "De 1,5 a 3 salários mínimos",
        "De 3 a 5 salários mínimos",
        "De 5 a 10 salários mínimos",
        "Acima de 10 salários mínimos",
    ],
    "beneficio_financeiro": [
        "Selecione...",
        "Sem benefício / valor integral",
        "Desconto comercial ou pontualidade",
        "Bolsa por desempenho / vestibular / ENEM",
        "Financiamento estudantil",
        "Convênio empresarial ou sindical",
    ],
    "tipo_escola": [
        "Selecione...",
        "Integralmente em escola pública",
        "Integralmente em escola particular",
        "Misto (pública e particular)",
        "EJA / Supletivo",
    ],
    "tempo_formado_em": [
        "Selecione...",
        "Concluído recentemente (até 1 ano)",
        "Entre 1 e 3 anos",
        "Entre 4 e 7 anos",
        "Há mais de 7 anos",
    ],
    "primeira_graduacao": [
        "Selecione...",
        "Sim, é a primeira graduação",
        "Não concluí outra graduação anteriormente",
        "Já possuo outro diploma de graduação",
    ],
    "recursos_ti": [
        "Computador ou notebook próprio",
        "Computador ou notebook compartilhado",
        "Apenas smartphone",
        "Internet banda larga (Wi-Fi) estável",
        "Apenas dados móveis (4G/5G)",
    ],
    "objetivo_profissional": [
        "Selecione...",
        "Primeiro emprego ou estágio na área",
        "Crescimento ou aumento de renda no emprego atual",
        "Transição de carreira",
        "Empreender / abrir negócio próprio",
        "Concursos públicos",
    ],
}

VALORES_INICIAIS = {
    "nome_completo": "",
    "curso_turno": "Selecione...",
    "faixa_etaria": "Selecione...",
    "cor_raca": "Selecione...",
    "estado_civil": "Selecione...",
    "bairro": "",
    "cidade": "",
    "transporte": "Selecione...",
    "pcd": "Selecione...",
    "canal_aquisicao": "Selecione...",
    "motivos_escolha": [],
    "concorrencia": "Selecione...",
    "atrito_matricula": "Selecione...",
    "situacao_trabalho": "Selecione...",
    "responsavel_financeiro": "Selecione...",
    "renda_familiar": "Selecione...",
    "beneficio_financeiro": "Selecione...",
    "tipo_escola": "Selecione...",
    "tempo_formado_em": "Selecione...",
    "primeira_graduacao": "Selecione...",
    "recursos_ti": [],
    "objetivo_profissional": "Selecione...",
    "aceite_lgpd": False,
}


# ==============================================================================
# 2. FUNÇÕES DE ETL, ANONIMIZAÇÃO E PERSISTÊNCIA EM EXCEL
# ==============================================================================
def padronizar_chave(chave: str) -> str:
    if chave is None or (isinstance(chave, float) and pd.isna(chave)):
        return ""
    return "".join(ch for ch in str(chave) if ch.isalnum()).upper().strip()


def gerar_id_anonimo(chave: str) -> str:
    chave_limpa = padronizar_chave(chave)
    bruto = f"{SALT_LGPD}:{chave_limpa}".encode("utf-8")
    return hashlib.sha256(bruto).hexdigest()[:14].upper()


def ler_base_bruta() -> pd.DataFrame:
    if not os.path.exists(ARQUIVO_EXCEL):
        return pd.DataFrame()
    try:
        df = pd.read_excel(
            ARQUIVO_EXCEL,
            sheet_name="Respostas_Brutas",
            dtype={"chave_inscricao": str},
        )
        if not df.empty and "chave_inscricao" in df.columns:
            df["chave_inscricao"] = df["chave_inscricao"].apply(padronizar_chave)
        return df
    except Exception as erro:
        st.error(f"Falha ao ler '{ARQUIVO_EXCEL}': {erro}")
        return pd.DataFrame()


def transformar_base(df_bruto: pd.DataFrame) -> pd.DataFrame:
    if df_bruto.empty:
        return pd.DataFrame()

    df = df_bruto.copy()
    df["chave_inscricao"] = df["chave_inscricao"].astype(str).apply(padronizar_chave)
    df["id_anonimo"] = df["chave_inscricao"].apply(gerar_id_anonimo)
    df["bairro"] = (
        df["bairro"].fillna("NÃO INFORMADO").astype(str).str.strip().str.upper()
    )
    df["cidade"] = (
        df["cidade"].fillna("NÃO INFORMADA").astype(str).str.strip().str.upper()
    )

    df["data_hora_envio"] = pd.to_datetime(df["data_hora_envio"], errors="coerce")
    df = df.sort_values("data_hora_envio").drop_duplicates(
        subset=["chave_inscricao"], keep="last"
    )

    partes_curso = df["curso_turno"].astype(str).str.split(" - ", n=1, expand=True)
    df["curso_nome"] = partes_curso[0].str.strip()
    df["turno"] = (
        partes_curso[1].fillna("Não Especificado").str.strip()
        if partes_curso.shape[1] > 1
        else "Não Especificado"
    )

    df["flag_pcd"] = df["pcd_necessidade"].apply(
        lambda x: 0 if str(x).strip() == "Não" else 1
    )
    df["flag_trabalha"] = df["situacao_trabalho"].apply(
        lambda x: 1 if str(x).startswith(("Trabalha", "Estágio")) else 0
    )
    df["flag_computador"] = df["recursos_tecnologicos"].apply(
        lambda x: 1 if "Computador ou notebook" in str(x) else 0
    )
    df["flag_apenas_celular"] = df["recursos_tecnologicos"].apply(
        lambda x: (
            1 if ("Apenas smartphone" in str(x) and "Computador" not in str(x)) else 0
        )
    )
    df["flag_wifi"] = df["recursos_tecnologicos"].apply(
        lambda x: 1 if "Wi-Fi" in str(x) else 0
    )
    df["flag_primeira_graduacao"] = df["primeira_graduacao"].apply(
        lambda x: 1 if str(x).startswith("Sim, é a primeira") else 0
    )

    mapa_renda = {
        "Até 1,5 salário mínimo": 1,
        "De 1,5 a 3 salários mínimos": 2,
        "De 3 a 5 salários mínimos": 3,
        "De 5 a 10 salários mínimos": 4,
        "Acima de 10 salários mínimos": 5,
    }
    mapa_idade = {
        "Menos de 18 anos": 1,
        "18 a 21 anos": 2,
        "22 a 25 anos": 3,
        "26 a 30 anos": 4,
        "31 a 40 anos": 5,
        "Acima de 40 anos": 6,
    }
    df["renda_ordinal"] = df["renda_familiar"].map(mapa_renda).fillna(0).astype(int)
    df["idade_ordinal"] = df["faixa_etaria"].map(mapa_idade).fillna(0).astype(int)
    df["data_hora_envio"] = df["data_hora_envio"].dt.strftime("%Y-%m-%d %H:%M:%S")

    return df.reset_index(drop=True)


def gravar_excel_seguro(df_bruto_atualizado: pd.DataFrame) -> bool:
    df_tratado = transformar_base(df_bruto_atualizado)
    pasta = os.path.dirname(os.path.abspath(ARQUIVO_EXCEL)) or "."
    caminho_temp = None
    try:
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=".xlsx", dir=pasta
        ) as tmp:
            caminho_temp = tmp.name

        with pd.ExcelWriter(caminho_temp, engine="openpyxl") as writer:
            df_bruto_atualizado.to_excel(
                writer, sheet_name="Respostas_Brutas", index=False
            )
            df_tratado.to_excel(writer, sheet_name="Base_Tratada", index=False)

        os.replace(caminho_temp, ARQUIVO_EXCEL)
        return True
    except PermissionError:
        st.error(
            f"O arquivo '{ARQUIVO_EXCEL}' parece estar aberto no Excel. Feche-o e tente salvar novamente."
        )
        if caminho_temp and os.path.exists(caminho_temp):
            os.remove(caminho_temp)
        return False
    except Exception as erro:
        st.error(f"Erro ao gravar o arquivo Excel: {erro}")
        if caminho_temp and os.path.exists(caminho_temp):
            os.remove(caminho_temp)
        return False


def salvar_resposta(registro: dict) -> bool:
    df_atual = ler_base_bruta()
    chave = padronizar_chave(registro["chave_inscricao"])
    registro["chave_inscricao"] = chave

    if not df_atual.empty and chave in df_atual["chave_inscricao"].values:
        df_atual = df_atual[df_atual["chave_inscricao"] != chave]

    df_final = pd.concat([df_atual, pd.DataFrame([registro])], ignore_index=True)
    return gravar_excel_seguro(df_final)


def remover_por_chave(chave: str) -> bool:
    df_atual = ler_base_bruta()
    chave_limpa = padronizar_chave(chave)
    if df_atual.empty or chave_limpa not in df_atual["chave_inscricao"].values:
        return False
    df_filtrado = df_atual[df_atual["chave_inscricao"] != chave_limpa]
    return gravar_excel_seguro(df_filtrado)


def zerar_sistema_completo() -> bool:
    """Apaga o arquivo Excel da base e zera o estado do formulário/sessão."""
    if os.path.exists(ARQUIVO_EXCEL):
        try:
            os.remove(ARQUIVO_EXCEL)
        except PermissionError:
            st.error(
                f"Não foi possível apagar '{ARQUIVO_EXCEL}' porque o arquivo está aberto no Excel. Feche-o e tente novamente."
            )
            return False
        except Exception as erro:
            st.error(f"Erro ao remover '{ARQUIVO_EXCEL}': {erro}")
            return False

    st.session_state["chave_ativa"] = ""
    st.session_state["respostas"] = {
        chave: list(valor) if isinstance(valor, list) else valor
        for chave, valor in VALORES_INICIAIS.items()
    }
    st.session_state["ciclo_form"] = st.session_state.get("ciclo_form", 0) + 1
    return True


# ==============================================================================
# 3. ESTADO DA SESSÃO E AUXILIARES DE FORMULÁRIO
# ==============================================================================
def _clonar_padrao() -> dict:
    return {
        chave: list(valor) if isinstance(valor, list) else valor
        for chave, valor in VALORES_INICIAIS.items()
    }


if "chave_ativa" not in st.session_state:
    st.session_state["chave_ativa"] = ""
if "ciclo_form" not in st.session_state:
    st.session_state["ciclo_form"] = 0
if "respostas" not in st.session_state:
    st.session_state["respostas"] = _clonar_padrao()


def resetar_respostas(incrementar_ciclo: bool = True):
    st.session_state["respostas"] = _clonar_padrao()
    if incrementar_ciclo:
        st.session_state["ciclo_form"] += 1


def carregar_respostas_existentes(chave: str) -> bool:
    resetar_respostas(incrementar_ciclo=True)
    st.session_state["chave_ativa"] = chave

    df = ler_base_bruta()
    if df.empty or chave not in df["chave_inscricao"].values:
        return False

    linha = df[df["chave_inscricao"] == chave].iloc[-1]
    r = st.session_state["respostas"]

    def _texto(coluna: str, padrao: str = "") -> str:
        val = linha.get(coluna, padrao)
        return padrao if pd.isna(val) else str(val).strip()

    r["nome_completo"] = _texto("nome_completo", "")
    r["curso_turno"] = _texto("curso_turno", "Selecione...")
    r["faixa_etaria"] = _texto("faixa_etaria", "Selecione...")
    r["cor_raca"] = _texto("cor_raca", "Selecione...")
    r["estado_civil"] = _texto("estado_civil", "Selecione...")
    r["bairro"] = _texto("bairro", "")
    r["cidade"] = _texto("cidade", "")
    r["transporte"] = _texto("transporte", "Selecione...")
    r["pcd"] = _texto("pcd_necessidade", "Selecione...")
    r["canal_aquisicao"] = _texto("canal_aquisicao", "Selecione...")
    r["concorrencia"] = _texto("concorrencia", "Selecione...")
    r["atrito_matricula"] = _texto("atrito_matricula", "Selecione...")
    r["situacao_trabalho"] = _texto("situacao_trabalho", "Selecione...")
    r["responsavel_financeiro"] = _texto("responsavel_financeiro", "Selecione...")
    r["renda_familiar"] = _texto("renda_familiar", "Selecione...")
    r["beneficio_financeiro"] = _texto("beneficio_financeiro", "Selecione...")
    r["tipo_escola"] = _texto("tipo_escola_em", "Selecione...")
    r["tempo_formado_em"] = _texto("tempo_formado_em", "Selecione...")
    r["primeira_graduacao"] = _texto("primeira_graduacao", "Selecione...")
    r["objetivo_profissional"] = _texto("objetivo_profissional", "Selecione...")

    motivos_texto = _texto("motivos_escolha", "")
    r["motivos_escolha"] = [
        item.strip()
        for item in motivos_texto.split(" | ")
        if item.strip() in OPCOES["motivos_escolha"]
    ]

    recursos_texto = _texto("recursos_tecnologicos", "")
    r["recursos_ti"] = [
        item.strip()
        for item in recursos_texto.split(" | ")
        if item.strip() in OPCOES["recursos_ti"]
    ]

    r["aceite_lgpd"] = bool(linha.get("lgpd_aceite", False))
    return True


def idx_seguro(valor: str, lista_opcoes: list) -> int:
    return lista_opcoes.index(valor) if valor in lista_opcoes else 0


def contar_campos_preenchidos(r: dict) -> tuple[int, int]:
    campos_select = [
        "curso_turno",
        "faixa_etaria",
        "cor_raca",
        "estado_civil",
        "transporte",
        "pcd",
        "canal_aquisicao",
        "concorrencia",
        "atrito_matricula",
        "situacao_trabalho",
        "responsavel_financeiro",
        "renda_familiar",
        "beneficio_financeiro",
        "tipo_escola",
        "tempo_formado_em",
        "primeira_graduacao",
        "objetivo_profissional",
    ]
    total = len(campos_select) + 6
    ok = sum(1 for c in campos_select if r.get(c) != "Selecione...")
    if len(r.get("nome_completo", "").strip().split()) >= 2:
        ok += 1
    if r.get("bairro", "").strip():
        ok += 1
    if r.get("cidade", "").strip():
        ok += 1
    if r.get("motivos_escolha"):
        ok += 1
    if r.get("recursos_ti"):
        ok += 1
    if r.get("aceite_lgpd"):
        ok += 1
    return ok, total


# ==============================================================================
# 4. NAVEGAÇÃO LATERAL
# ==============================================================================
with st.sidebar:
    st.title("🎓 Censo Discente")
    st.markdown("Coleta estruturada, pipeline ETL e apoio à decisão institucional.")
    st.divider()
    perfil = st.radio(
        "Área do sistema:",
        ["📝 Questionário do Aluno", "🔐 Painel de Dados (Admin)"],
    )
    st.divider()
    st.caption("LGPD — Lei nº 13.709/2018")


# ==============================================================================
# 5. TELA DO ALUNO
# ==============================================================================
if perfil == "📝 Questionário do Aluno":
    st.title("Censo Institucional dos Ingressantes")
    st.markdown(
        "Responda ao questionário abaixo para apoiar políticas de permanência, "
        "bolsas, infraestrutura digital e orientação de carreira."
    )

    st.subheader("🔑 1. Identificação pela Chave de Inscrição")
    col_in, col_btn = st.columns([3, 1])
    with col_in:
        chave_digitada = st.text_input(
            "Chave de Inscrição, RA ou CPF (somente letras e números):",
            placeholder="Ex: INS2026001 ou 12345678900",
        )
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Acessar Formulário", type="primary", use_container_width=True):
            chave_limpa = padronizar_chave(chave_digitada)
            if len(chave_limpa) < 4:
                st.error("Digite uma chave válida com pelo menos 4 caracteres.")
            else:
                ja_existe = carregar_respostas_existentes(chave_limpa)
                if ja_existe:
                    st.info(
                        f"Cadastro encontrado para **{chave_limpa}**. Os campos foram carregados para edição."
                    )
                else:
                    st.success(
                        f"Chave **{chave_limpa}** habilitada. Preencha os blocos abaixo."
                    )

    chave_atual = st.session_state.get("chave_ativa", "")
    if not chave_atual:
        st.warning(
            "Informe sua **Chave de Inscrição** acima e clique em **Acessar Formulário** para iniciar."
        )
        st.stop()

    r = st.session_state["respostas"]
    ciclo = st.session_state["ciclo_form"]

    col_st, col_sair = st.columns([4, 1])
    with col_st:
        st.info(f"Sessão ativa — Chave de Inscrição: **{chave_atual}**")
    with col_sair:
        if st.button("Trocar Chave", use_container_width=True):
            resetar_respostas(incrementar_ciclo=True)
            st.session_state["chave_ativa"] = ""
            st.rerun()

    ok_qtd, total_qtd = contar_campos_preenchidos(r)
    st.progress(
        ok_qtd / total_qtd,
        text=f"Preenchimento estimado: {ok_qtd} de {total_qtd} itens concluídos",
    )

    with st.form(f"form_censo_{ciclo}"):
        st.header("Bloco 1: Perfil Demográfico e Mobilidade")
        c1, c2 = st.columns(2)
        with c1:
            nome_completo = st.text_input(
                "Nome Completo:",
                value=r["nome_completo"],
                placeholder="Digite nome e sobrenome",
            )
            curso_turno = st.selectbox(
                "Curso e Turno:",
                OPCOES["curso_turno"],
                index=idx_seguro(r["curso_turno"], OPCOES["curso_turno"]),
            )
            faixa_etaria = st.selectbox(
                "Faixa etária:",
                OPCOES["faixa_etaria"],
                index=idx_seguro(r["faixa_etaria"], OPCOES["faixa_etaria"]),
            )
            cor_raca = st.selectbox(
                "Cor ou raça (IBGE):",
                OPCOES["cor_raca"],
                index=idx_seguro(r["cor_raca"], OPCOES["cor_raca"]),
            )
        with c2:
            estado_civil = st.selectbox(
                "Estado civil e filhos:",
                OPCOES["estado_civil"],
                index=idx_seguro(r["estado_civil"], OPCOES["estado_civil"]),
            )
            bairro = st.text_input(
                "Bairro de residência:",
                value=r["bairro"],
                placeholder="Ex: Marambaia",
            )
            cidade = st.text_input(
                "Cidade / UF de residência:",
                value=r["cidade"],
                placeholder="Ex: Belém - PA",
            )
            transporte = st.selectbox(
                "Principal meio de transporte:",
                OPCOES["transporte"],
                index=idx_seguro(r["transporte"], OPCOES["transporte"]),
            )

        pcd = st.selectbox(
            "Deficiência ou necessidade educacional específica (PcD / Neurodivergência):",
            OPCOES["pcd"],
            index=idx_seguro(r["pcd"], OPCOES["pcd"]),
        )

        st.divider()
        st.header("Bloco 2: Captação e Jornada de Matrícula")
        c3, c4 = st.columns(2)
        with c3:
            canal_aquisicao = st.selectbox(
                "Como conheceu a instituição?",
                OPCOES["canal_aquisicao"],
                index=idx_seguro(r["canal_aquisicao"], OPCOES["canal_aquisicao"]),
            )
            motivos_escolha = st.multiselect(
                "Principais motivos da escolha (até 2 opções):",
                OPCOES["motivos_escolha"],
                default=r["motivos_escolha"],
                max_selections=2,
            )
        with c4:
            concorrencia = st.selectbox(
                "Avaliou outras instituições antes da matrícula?",
                OPCOES["concorrencia"],
                index=idx_seguro(r["concorrencia"], OPCOES["concorrencia"]),
            )
            atrito_matricula = st.selectbox(
                "Maior ponto de atrito ou dúvida na matrícula:",
                OPCOES["atrito_matricula"],
                index=idx_seguro(r["atrito_matricula"], OPCOES["atrito_matricula"]),
            )

        st.divider()
        st.header("Bloco 3: Perfil Socioeconômico e Financeiro")
        c5, c6 = st.columns(2)
        with c5:
            situacao_trabalho = st.selectbox(
                "Situação de trabalho atual:",
                OPCOES["situacao_trabalho"],
                index=idx_seguro(r["situacao_trabalho"], OPCOES["situacao_trabalho"]),
            )
            responsavel_financeiro = st.selectbox(
                "Principal responsável financeiro pelo curso:",
                OPCOES["responsavel_financeiro"],
                index=idx_seguro(
                    r["responsavel_financeiro"], OPCOES["responsavel_financeiro"]
                ),
            )
        with c6:
            renda_familiar = st.selectbox(
                "Renda familiar mensal total:",
                OPCOES["renda_familiar"],
                index=idx_seguro(r["renda_familiar"], OPCOES["renda_familiar"]),
            )
            beneficio_financeiro = st.selectbox(
                "Utiliza bolsa, desconto ou financiamento?",
                OPCOES["beneficio_financeiro"],
                index=idx_seguro(
                    r["beneficio_financeiro"], OPCOES["beneficio_financeiro"]
                ),
            )

        st.divider()
        st.header("Bloco 4: Histórico Escolar, Conectividade e Carreira")
        c7, c8 = st.columns(2)
        with c7:
            tipo_escola = st.selectbox(
                "Tipo de escola no Ensino Médio:",
                OPCOES["tipo_escola"],
                index=idx_seguro(r["tipo_escola"], OPCOES["tipo_escola"]),
            )
            tempo_formado_em = st.selectbox(
                "Tempo de conclusão do Ensino Médio:",
                OPCOES["tempo_formado_em"],
                index=idx_seguro(r["tempo_formado_em"], OPCOES["tempo_formado_em"]),
            )
            primeira_graduacao = st.selectbox(
                "É a primeira graduação?",
                OPCOES["primeira_graduacao"],
                index=idx_seguro(r["primeira_graduacao"], OPCOES["primeira_graduacao"]),
            )
        with c8:
            recursos_ti = st.multiselect(
                "Recursos tecnológicos disponíveis para estudo:",
                OPCOES["recursos_ti"],
                default=r["recursos_ti"],
            )
            objetivo_profissional = st.selectbox(
                "Principal objetivo profissional com o curso:",
                OPCOES["objetivo_profissional"],
                index=idx_seguro(
                    r["objetivo_profissional"], OPCOES["objetivo_profissional"]
                ),
            )

        st.divider()
        st.header("📜 Consentimento LGPD")
        with st.expander("Ler termos de tratamento de dados (Lei nº 13.709/2018)"):
            st.markdown(
                """
                Os dados informados neste questionário são tratados exclusivamente para fins
                institucionais, estatísticos, de planejamento acadêmico, acessibilidade e
                melhoria dos serviços educacionais, conforme a Lei Geral de Proteção de Dados
                (Lei nº 13.709/2018). Você pode solicitar atualização, anonimização ou exclusão
                dos seus dados pelos canais institucionais.
                """
            )
        aceite_lgpd = st.checkbox(
            "Declaro que li e concordo com o tratamento dos meus dados pessoais nos termos da LGPD.",
            value=r["aceite_lgpd"],
        )

        btn_salvar = st.form_submit_button(
            "💾 Salvar Questionário", type="primary", use_container_width=True
        )

    if st.button("🧹 Limpar Campos do Formulário", use_container_width=True):
        resetar_respostas(incrementar_ciclo=True)
        st.rerun()

    if btn_salvar:
        r.update(
            {
                "nome_completo": nome_completo,
                "curso_turno": curso_turno,
                "faixa_etaria": faixa_etaria,
                "cor_raca": cor_raca,
                "estado_civil": estado_civil,
                "bairro": bairro,
                "cidade": cidade,
                "transporte": transporte,
                "pcd": pcd,
                "canal_aquisicao": canal_aquisicao,
                "motivos_escolha": motivos_escolha,
                "concorrencia": concorrencia,
                "atrito_matricula": atrito_matricula,
                "situacao_trabalho": situacao_trabalho,
                "responsavel_financeiro": responsavel_financeiro,
                "renda_familiar": renda_familiar,
                "beneficio_financeiro": beneficio_financeiro,
                "tipo_escola": tipo_escola,
                "tempo_formado_em": tempo_formado_em,
                "primeira_graduacao": primeira_graduacao,
                "recursos_ti": recursos_ti,
                "objetivo_profissional": objetivo_profissional,
                "aceite_lgpd": aceite_lgpd,
            }
        )

        pendencias = []
        if len(nome_completo.strip().split()) < 2:
            pendencias.append("Informe nome e sobrenome completos.")
        if curso_turno == "Selecione...":
            pendencias.append("Selecione o curso e turno.")
        if faixa_etaria == "Selecione...":
            pendencias.append("Selecione a faixa etária.")
        if cor_raca == "Selecione...":
            pendencias.append("Selecione cor ou raça.")
        if estado_civil == "Selecione...":
            pendencias.append("Selecione o estado civil.")
        if not bairro.strip() or not cidade.strip():
            pendencias.append("Preencha bairro e cidade/UF.")
        if transporte == "Selecione...":
            pendencias.append("Selecione o meio de transporte.")
        if pcd == "Selecione...":
            pendencias.append("Responda sobre PcD / neurodivergência.")
        if canal_aquisicao == "Selecione...":
            pendencias.append("Selecione como conheceu a instituição.")
        if not motivos_escolha:
            pendencias.append("Escolha ao menos 1 motivo da escolha.")
        if concorrencia == "Selecione...":
            pendencias.append("Responda se avaliou outras instituições.")
        if atrito_matricula == "Selecione...":
            pendencias.append("Selecione o ponto de atrito na matrícula.")
        if situacao_trabalho == "Selecione...":
            pendencias.append("Selecione a situação de trabalho.")
        if responsavel_financeiro == "Selecione...":
            pendencias.append("Selecione o responsável financeiro.")
        if renda_familiar == "Selecione...":
            pendencias.append("Selecione a renda familiar mensal.")
        if beneficio_financeiro == "Selecione...":
            pendencias.append("Selecione a situação de bolsa/benefício.")
        if tipo_escola == "Selecione...":
            pendencias.append("Selecione o tipo de escola do Ensino Médio.")
        if tempo_formado_em == "Selecione...":
            pendencias.append("Selecione o tempo de conclusão do Ensino Médio.")
        if primeira_graduacao == "Selecione...":
            pendencias.append("Informe se é a primeira graduação.")
        if not recursos_ti:
            pendencias.append("Selecione ao menos 1 recurso tecnológico.")
        if objetivo_profissional == "Selecione...":
            pendencias.append("Selecione o objetivo profissional.")
        if not aceite_lgpd:
            pendencias.append("Marque o aceite do termo LGPD para salvar.")

        if pendencias:
            for item in pendencias:
                st.error(f"⚠️ {item}")
        else:
            novo_registro = {
                "chave_inscricao": chave_atual,
                "data_hora_envio": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "nome_completo": nome_completo.strip().upper(),
                "curso_turno": curso_turno,
                "faixa_etaria": faixa_etaria,
                "cor_raca": cor_raca,
                "estado_civil": estado_civil,
                "bairro": bairro.strip().upper(),
                "cidade": cidade.strip().upper(),
                "transporte": transporte,
                "pcd_necessidade": pcd,
                "canal_aquisicao": canal_aquisicao,
                "motivos_escolha": " | ".join(motivos_escolha),
                "concorrencia": concorrencia,
                "atrito_matricula": atrito_matricula,
                "situacao_trabalho": situacao_trabalho,
                "responsavel_financeiro": responsavel_financeiro,
                "renda_familiar": renda_familiar,
                "beneficio_financeiro": beneficio_financeiro,
                "tipo_escola_em": tipo_escola,
                "tempo_formado_em": tempo_formado_em,
                "primeira_graduacao": primeira_graduacao,
                "recursos_tecnologicos": " | ".join(recursos_ti),
                "objetivo_profissional": objetivo_profissional,
                "lgpd_aceite": True,
            }
            if salvar_resposta(novo_registro):
                st.success("✅ Dados salvos e processados no pipeline ETL com sucesso!")
                st.balloons()


# ==============================================================================
# 6. TELA DO ADMINISTRADOR
# ==============================================================================
elif perfil == "🔐 Painel de Dados (Admin)":
    st.title("🔐 Painel Administrativo — Base Consolidada e ETL")
    senha = st.text_input(
        "Senha de acesso:", type="password", placeholder="Digite a senha"
    )

    if senha != SENHA_ADMIN:
        if senha:
            st.error("Senha inválida.")
        st.info(
            "Informe a senha administrativa para consultar métricas e exportar bases."
        )
        st.stop()

    df_bruto = ler_base_bruta()
    df_tratado = transformar_base(df_bruto)

    if df_tratado.empty:
        st.warning("Ainda não há registros salvos na base.")
    else:
        st.subheader("🎯 Filtros")
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            lista_cursos = ["Todos"] + sorted(
                df_tratado["curso_nome"].dropna().unique().tolist()
            )
            curso_sel = st.selectbox("Filtrar por curso:", lista_cursos)
        with f_col2:
            lista_turnos = ["Todos"] + sorted(
                df_tratado["turno"].dropna().unique().tolist()
            )
            turno_sel = st.selectbox("Filtrar por turno:", lista_turnos)

        df_filtrado = df_tratado.copy()
        if curso_sel != "Todos":
            df_filtrado = df_filtrado[df_filtrado["curso_nome"] == curso_sel]
        if turno_sel != "Todos":
            df_filtrado = df_filtrado[df_filtrado["turno"] == turno_sel]

        st.subheader("📊 Indicadores Consolidados")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Respondentes", len(df_filtrado))
        m2.metric("Trabalham / Estágio", int(df_filtrado["flag_trabalha"].sum()))
        m3.metric("Com Computador/Notebook", int(df_filtrado["flag_computador"].sum()))
        m4.metric("PcD / Neurodivergência", int(df_filtrado["flag_pcd"].sum()))

        st.divider()
        st.subheader("📈 Gráficos Analíticos")
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Respondentes por Curso / Turno**")
            contagem_curso = df_filtrado["curso_turno"].value_counts()
            st.bar_chart(contagem_curso)

            st.markdown("**Renda Familiar Mensal**")
            contagem_renda = df_filtrado["renda_familiar"].value_counts()
            st.bar_chart(contagem_renda)

        with g2:
            st.markdown("**Situação de Trabalho**")
            contagem_trabalho = df_filtrado["situacao_trabalho"].value_counts()
            st.bar_chart(contagem_trabalho)

            st.markdown("**Canal de Aquisição**")
            contagem_canal = df_filtrado["canal_aquisicao"].value_counts()
            st.bar_chart(contagem_canal)

        st.divider()
        st.subheader("📋 Base Tratada")
        st.dataframe(df_filtrado, use_container_width=True)

        st.subheader("🗑️ Remover Registro Individual")
        chaves_disponiveis = df_bruto["chave_inscricao"].dropna().unique().tolist()
        if chaves_disponiveis:
            chave_remover = st.selectbox(
                "Selecione uma chave para remover:", chaves_disponiveis
            )
            if st.button("Remover Chave Selecionada"):
                if remover_por_chave(chave_remover):
                    st.success(
                        f"Registro da chave '{chave_remover}' removido com sucesso."
                    )
                    st.rerun()

    st.divider()
    st.subheader("⚠️ Resetar Tudo e Zerar Sistema")
    st.warning(
        f"Esta ação apaga permanentemente o arquivo '{ARQUIVO_EXCEL}', zera todas as respostas "
        "e limpa o formulário ativo para iniciar uma nova coleta do zero."
    )

    confirmar_reset = st.checkbox(
        "Confirmo que desejo zerar todas as informações e apagar a base atual.",
        key="confirmar_reset_admin",
    )

    if st.button(
        "🔄 Resetar Tudo e Zerar Informações",
        type="primary",
        disabled=not confirmar_reset,
        use_container_width=True,
    ):
        if zerar_sistema_completo():
            st.success(
                "Base e informações zeradas com sucesso! Sistema pronto para nova pesquisa."
            )
            st.rerun()