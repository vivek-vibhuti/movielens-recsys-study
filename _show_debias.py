import json
for m in ['SASRec', 'BERT4Rec', 'LightGCN']:
    d = json.load(open(f'debias_ml100k_{m}.json'))
    print('===', m, 'selection:', d['selection_split'], 'test evals:', d['test_evaluations'])
    for op, b in d['operators'].items():
        s = b['selected']
        lam = b['selected_lambda']
        print(f"  {op:7s} lam={lam:<5} test HR={s['HR@10']:.4f} NDCG={s['NDCG@10']:.4f} "
              f"Cov={s['ItemCoverage@10']:.4f} dNDCG={b['delta_ndcg']:+.4f} "
              f"p={b['p_ndcg']:.3f} dCov={b['delta_coverage']:+.4f} pCov={b['p_coverage']:.4f}")
