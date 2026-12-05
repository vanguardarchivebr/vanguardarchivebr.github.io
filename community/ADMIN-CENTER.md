# Admin Center local

Execute na raiz do repositório: python scripts/admin_center.py (Python com Tkinter).
Dashboard, busca de cartas por nome/código/nação/arquétipo/edição, importação JSON, auditoria, decisões individuais, edição de associação de arquétipo, exportação de relatório e catálogo revisado, histórico da sessão exportável.
O painel não altera o catálogo original, não publica no GitHub e não verifica fontes online. A edição de arquétipo passa pelo mesmo fluxo editorial. Para outras alterações de atributos, prepare um lote JSON. O histórico é mantido em memória até exportação. Não é um servidor nem possui autenticação. Revise o catálogo exportado antes de um commit separado. Testes automatizados verificam sintaxe e motor de auditoria; teste visual manual necessário.
