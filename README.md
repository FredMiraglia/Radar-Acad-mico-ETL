# DataCenso IES — Coleta, ETL e Analytics Discente

Aplicação web em **Python** e **Streamlit** para coleta estruturada de dados do censo discente, com **pipeline ETL** em Pandas, anonimização de identificadores em conformidade com a **LGPD**, persistência segura em Excel (`openpyxl`) e painel administrativo com filtros, indicadores, gráficos e reset completo da base.

## Funcionalidades

### Questionário do Aluno
* **Acesso por Chave de Inscrição:** padronização da chave de inscrição/identificador e carregamento de respostas anteriores para atualização, quando já existentes.
* **Formulário Estruturado em Blocos:**
  1. Perfil Demográfico e Mobilidade
  2. Captação e Jornada de Matrícula
  3. Perfil Socioeconômico e Financeiro
  4. Histórico Escolar, Conectividade e Carreira
* **Validação e Consentimento LGPD:** verificação de preenchimento obrigatório e aceite explícito dos termos de tratamento de dados (Lei nº 13.709/2018).

### Pipeline ETL e Persistência
* **Limpeza e Padronização:** normalização de textos, datas e chaves, além de remoção de duplicidades mantendo o envio mais recente por chave.
* **Anonimização:** geração de identificador anonimizado (`id_anonimo`) via hash SHA-256 com *salt*.
* **Variáveis Analíticas e Flags:** extração de curso e turno, mapeamento ordinal de renda e faixa etária e criação de indicadores binários (`flag_pcd`, `flag_trabalha`, `flag_computador`, `flag_apenas_celular`, `flag_wifi`, `flag_primeira_graduacao`).
* **Gravação em Excel:** persistência em arquivo temporário seguida de substituição atômica (`os.replace`), gerando as abas `Respostas_Brutas` e `Base_Tratada`.

### Painel Administrativo
* **Acesso Protegido por Senha:** autenticação simples configurável via variável de ambiente.
* **Filtros Dinâmicos:** segmentação por curso e turno.
* **Indicadores e Gráficos:** métricas consolidadas e gráficos de barras por curso/turno, situação de trabalho, renda familiar e canal de aquisição.
* **Gestão da Base:** exclusão de registro individual por chave e reset completo do sistema com confirmação em duas etapas.

## Estrutura do Projeto

```text
.
├── main.py                        # Aplicação Streamlit, pipeline ETL e painéis
├── requirements.txt               # Dependências do projeto
├── base_alunos_institucional.xlsx # Gerado automaticamente após o primeiro salvamento
└── README.md                      # Documentação do projeto
