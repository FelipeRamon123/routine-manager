# Routine Manager (Gestor de Rotina)

[English](README.md) | **Português (Brasil)** | [Español](README.es.md)

## O que é?

Uma skill para organizar a rotina e o trabalho dentro do ChatGPT. Conecta Space, Pastas, Pages e Chats/Projetos a uma central de operações adaptada às suas responsabilidades pessoais e profissionais.

![Demonstração ilustrativa da central de operações no ChatGPT](assets/workspace-pt.png)

## Por quê?

As conversas são ambientes de trabalho, mas decisões, próximas ações, prazos e arquivos ficam difíceis de reencontrar quando se espalham por várias conversas. A central oferece uma visão compacta dos compromissos sem substituir os ambientes onde o trabalho e o conhecimento já estão.

## Como funciona?

![Visão geral do Gestor de Rotina](assets/workflow-pt.png)

| Camada | Finalidade |
|---|---|
| Frentes e projetos | Responsabilidades e resultados concretos |
| Tarefas e calendário | Próximas ações, compromissos e realizações |
| Someday/Maybe | Possibilidades ainda sem compromisso |
| Pastas de arquivos | Entregáveis reais, vinculados aos projetos |
| Governança | Convenções acordadas e monitoramentos verificados |
| Módulos opcionais | Formação, publicações, capacidades e encaminhamento de conhecimento |

Na primeira utilização, o assistente propõe a estrutura da pessoa e pede aprovação antes de criar recursos. Comece em branco ou autorize fontes específicas de contexto. Compartilham-se os formatos visuais e a metodologia; dados privados, permissões e links pertencem a cada pessoa. Nenhum agendamento é ativado por padrão.

## Como utilizar?

1. [Baixe o ZIP instalável](https://github.com/FelipeRamon123/routine-manager/releases/tag/v1.0.0) e envie a uma conversa do ChatGPT com acesso ao Plugin Creator e às Pages nativas. Peça para instalar o plugin.
2. Acione **Routine Manager**: "Me ajude a configurar minha central de operações conforme minhas responsabilidades. Proponha primeiro a estrutura e deixe-me aprovar as fontes e o plano."
3. Aprove o plano concreto. O assistente consulta recursos existentes, cria somente os módulos escolhidos e devolve os links da sua própria central.
4. Depois, diga "Registre esta tarefa", "Atualize o projeto", "Registre este estudo" ou "Revise minha central".

No Codex, a configuração de acionamento explícito desativa a seleção automática. Outros ambientes podem oferecer controles diferentes. Acione-a na conversa pertinente. Depois da configuração, ela pode propor uma revisão diária dos prazos ou outro monitoramento periódico pertinente. Com autorização separada e suporte a agendamentos, o monitoramento pode atualizar a central a partir das fontes autorizadas e avisar sobre mudanças relevantes.

### Ambientes

- ChatGPT / Dot: Pages e pastas nativas quando disponíveis; caso contrário, alternativa textual ou portátil.
- Codex e agentes locais: pasta Agent Skills e motor Python offline opcional.
- Outros ambientes: formato compartilhável; persistência e permissões são verificadas na instalação.

### Execução local

Python 3.10+ sem dependências externas. Na pasta `skills/routine-manager`, configure uma cópia de `assets/config.example.json` e escolha um diretório novo.

```sh
python scripts/center.py plan --root ./my-center --config assets/config.example.json --output plan.json
# Revise plan.json e use o approval_hash aprovado:
python scripts/center.py apply --root ./my-center --plan plan.json --approve YOUR_APPROVED_HASH
python scripts/center.py audit --root ./my-center
```

Abra `my-center/index.html`. O assistente atualiza os registros pelo contrato e revisão vigente; não há comandos locais de exclusão ou agendamento.

[Instruções da skill](skills/routine-manager/SKILL.md) · [Adaptadores](skills/routine-manager/references/hosts.md) · [Referências](REFERENCES.md)

[Licença MIT](LICENSE) · Versão 1.0.0
