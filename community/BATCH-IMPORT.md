# Importação editorial em lote

O módulo scripts/batch_audit.py opera offline sobre JSON autorizado (schemaVersion: 1, authorizedExport: true, cards: []). A declaração de autorização não comprova licença. Não busca fontes nem certifica identidade.

1. python scripts/batch_audit.py lote.json --report relatorio.json
2. Revise entries, changes, rejected, sameNameOtherCodes e statuses. O terminal informa reportHash. Compare cada carta com a fonte oficial.
3. Crie aprovacao.json com reportHash, reviewer e decisions (cada item: id do relatório, action approve ou reject, evidence URL oficial, note justificativa). Aprovação parcial é permitida; omitidos não entram.
4. python scripts/batch_audit.py lote.json --report relatorio.json --approval aprovacao.json --output catalog-revisado.json
5. Revise o diff e substitua community/catalog.json em commit editorial separado. Execute os testes.

O catálogo original nunca é sobrescrito pelo módulo. Relatórios desatualizados são recusados. Duplicatas idênticas são agrupadas; conflitos são rejeitados. Registros na fila pendente exigem resolução manual antes da aprovação. Imagens novas exigem fluxo separado. A contagem por nação/edição e nomes distintos é estrutural. O importador legado permanece disponível, mas prefira este fluxo para alterações editoriais. Não armazene dados pessoais nos arquivos de revisão.
