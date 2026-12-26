// Public correction dated 26 December 2026. Preserve the audited historical
// projection. Apply the orders of 1 March and 25 April 2017 only to these IDs.
const base = '393ff2acd9d39f55f8ea5366560995adecfdff077e4107c67d8b644b2c1a81db';
const updates = {
  "LZ-CIV-033": {
    "en": {
      "Origin_Organ": "Court of First Instance No. 2, Arrecife",
      "Current_Custodian": "Current custody unverified",
      "Secondary_Reference": "P.O. 213/2015 · Joinder refused on 1 March 2017",
      "Connection": "Sun Park · owners’ community",
      "Object_or_Purpose": "Challenge to the notice convening the Sun Park owners’ meeting of 10 April 2014 and the ensuing acts",
      "Status": "Joinder refused on 1 March 2017",
      "Latest_Known_Event": "1 March 2017 · Court 2 refused joinder. Court 5 recorded the refusal on 25 April.",
      "Appeal_or_Review": "Later orders pending verification",
      "Parent_Master_ID": "",
      "Linked_Proceedings": "",
      "Open_Reference_Gap": "The final outcome of the main case and the separate interim proceedings still needs verification."
    },
    "es": {
      "Origin_Organ": "Juzgado de Primera Instancia n.º 2 de Arrecife",
      "Current_Custodian": "Custodia actual sin verificar",
      "Secondary_Reference": "P.O. 213/2015 · Acumulación denegada el 1 de marzo de 2017",
      "Connection": "Sun Park · comunidad de propietarios",
      "Object_or_Purpose": "Impugnación de la convocatoria de la junta de propietarios de Sun Park de 10 de abril de 2014 y de los actos derivados",
      "Status": "Acumulación denegada el 1 de marzo de 2017",
      "Latest_Known_Event": "1 de marzo de 2017 · El Juzgado 2 denegó la acumulación. El Juzgado 5 dejó constancia el 25 de abril.",
      "Appeal_or_Review": "Pendientes de verificar las resoluciones posteriores",
      "Parent_Master_ID": "",
      "Linked_Proceedings": "",
      "Open_Reference_Gap": "Falta verificar cómo concluyeron el procedimiento principal y la pieza separada de medidas cautelares."
    }
  },
  "LZ-CIV-034": {
    "en": {
      "Origin_Organ": "Court of First Instance No. 5, Arrecife",
      "Current_Custodian": "Current custody unverified",
      "Secondary_Reference": "P.O. 562/2014 · Joinder refused on 1 March 2017",
      "Connection": "Sun Park · owners’ community",
      "Object_or_Purpose": "Challenge to the Sun Park owners’ meetings of 10 April and 28 August 2014",
      "Status": "Joinder refused on 1 March 2017",
      "Latest_Known_Event": "2 October 2020 · Intervention refused after remand. Challenge pending verification.",
      "Appeal_or_Review": "Las Palmas Provincial Court, Section V, appeal 190/2019, judgment 233/2020",
      "Parent_Master_ID": "",
      "Linked_Proceedings": "",
      "Open_Reference_Gap": "The outcome of the challenge to the refusal of intervention, service and any subsequent judgment remain unverified."
    },
    "es": {
      "Origin_Organ": "Juzgado de Primera Instancia n.º 5 de Arrecife",
      "Current_Custodian": "Custodia actual sin verificar",
      "Secondary_Reference": "P.O. 562/2014 · Acumulación denegada el 1 de marzo de 2017",
      "Connection": "Sun Park · comunidad de propietarios",
      "Object_or_Purpose": "Impugnación de las juntas de propietarios de Sun Park de 10 de abril y 28 de agosto de 2014",
      "Status": "Acumulación denegada el 1 de marzo de 2017",
      "Latest_Known_Event": "2 de octubre de 2020 · Intervención denegada tras la retroacción. Resultado del recurso pendiente de verificar.",
      "Appeal_or_Review": "Audiencia Provincial de Las Palmas, Sección Quinta, rollo 190/2019, sentencia 233/2020",
      "Parent_Master_ID": "",
      "Linked_Proceedings": "",
      "Open_Reference_Gap": "Faltan por verificar el resultado del recurso contra la denegación de la intervención, la notificación y la eventual sentencia posterior."
    }
  }
};
const a = 'LZ-CIV-033', b = 'LZ-CIV-034';
const edge = 'REL-PARENT_CHILD-LZ-CIV-033-LZ-CIV-034';
const cluster = 'CTX-CONNECTION-75648881EC16';

export function applySunParkCorrection(payload, lang) {
  if (payload.canonical_source_sha256 !== base) return false;
  const first = payload.records.find(r => r.Master_ID === a);
  const second = payload.records.find(r => r.Master_ID === b);
  if (first?.Reference !== 'P.O. 562/2014' || second?.Reference !== 'P.O. 213/2015' ||
      second.Parent_Master_ID !== a || first.Parent_Master_ID ||
      first.Linked_Proceedings || second.Linked_Proceedings) return false;
  for (const record of [first, second]) Object.assign(record, updates[record.Master_ID][lang]);
  return true;
}

export function amendSunParkMap(graph, lang) {
  const prior = graph.relationships.find(r => r.id === edge);
  const pair = graph.node_dispositions.filter(n => n.master_id === a || n.master_id === b);
  const context = graph.context_clusters.find(c => c.id === cluster);
  if (!prior || !context || prior.supporting_assertion_count !== 1 ||
      prior.source?.evidence_status !== 'VERIFIED_PROCEDURAL' ||
      pair.length !== 2 || !pair.every(n => n.relationship_ids.length === 1 &&
        n.relationship_ids[0] === edge && n.context_cluster_ids.includes(cluster) &&
        n.finite_test?.related_proceedings?.direct_master_ids?.length === 1)) return false;
  const why = {
    en: 'Court 2 refused joinder on 1 March 2017. On 25 April Court 5 recorded the refusal. Both disputes concerned the Sun Park owners’ meetings.',
    es: 'El Juzgado 2 denegó la acumulación el 1 de marzo de 2017. El Juzgado 5 dejó constancia el 25 de abril. Ambos pleitos trataban de juntas de propietarios de Sun Park.'
  };
  graph.relationships = graph.relationships.filter(r => r.id !== edge);
  Object.assign(context, {
    label_en: updates[a].en.Connection, label_es: updates[a].es.Connection,
    why_en: why.en, why_es: why.es
  });
  for (const n of pair) {
    const row = updates[n.master_id];
    const isAppeal = n.master_id === b;
    Object.assign(n, {
      primary_classification: 'CONTROLLED_CONTEXTUAL_BRIDGE',
      relationship_ids: [],
      basis: { kind: 'CONTEXT_CLUSTER_MEMBERSHIP', primary_context_cluster_id: cluster },
      why_en: why.en, why_es: why.es,
      next_source_needed_en: row.en.Open_Reference_Gap,
      next_source_needed_es: row.es.Open_Reference_Gap
    });
    const ft = n.finite_test;
    ft.question = isAppeal ? {
      en: 'What did the court decide after refusing intervention on 2 October 2020, and when was the decision served?',
      es: '¿Qué resolvió el juzgado tras denegar la intervención el 2 de octubre de 2020 y cuándo se notificó?'
    } : {
      en: 'Which orders disposed of the main claim and the interim proceedings in PO 562/2014?',
      es: '¿Qué resoluciones pusieron fin al pleito principal y a las medidas cautelares del PO 562/2014?'
    };
    ft.recorded_object = row[lang].Object_or_Purpose;
    ft.source_needed = {en: row.en.Open_Reference_Gap, es: row.es.Open_Reference_Gap};
    Object.assign(ft.competent_organ, {recorded_candidate: row[lang].Origin_Organ, basis_field: 'Origin_Organ'});
    Object.assign(ft.related_proceedings, {
      direct_master_ids: [], direct: [], connection_statuses: ['MATERIALLY_RELEVANT_CONTEXT']
    });
    ft.decision_dependency = isAppeal ? {
      en: 'The appeal required the court to decide intervention first. The owner was to be heard on the concession only if admitted.',
      es: 'La Audiencia exigió resolver primero la intervención. Solo si se admitía a la propietaria debía oírsela sobre el allanamiento.'
    } : why;
    const alternative = isAppeal ? {
      en: 'The judge relied on later acquisitions, insufficient direct and legitimate interest and the failure to specify a side.',
      es: 'La jueza se basó en adquisiciones posteriores, interés directo y legítimo insuficiente y falta de indicación de la posición procesal.'
    } : {
      en: 'Common issues may explain a stay even though joinder was refused.',
      es: 'La coincidencia de cuestiones puede explicar una suspensión aunque se denegara la acumulación.'
    };
    // Keep the competence, personal attribution and file-specific safeguards
    // when displaying the December correction in either language.
    const contrary = {
      en: 'The strongest hypothetical innocent or contrary explanation could be the following. ' +
          alternative.en + ' Treat it as established only if the primary record establishes that the legally competent organ applied it. No act is attributed by this model to the recorded candidate.',
      es: 'La explicación inocente o contraria hipotética más fuerte podría ser la siguiente. ' +
          alternative.es + ' Tenerla por acreditada solo si la fuente primaria acredita que el órgano legalmente competente la aplicó. Este modelo no atribuye actuación alguna al candidato registrado.'
    };
    ft.contrary_explanation = ft.strongest_contrary_or_innocent_explanation = contrary;
    ft.if_confirmed = {
      en: 'If the requested primary record confirms the later order, the legally competent organ could determine within its powers its effect, service and finality. The recorded candidate is not treated as competent merely because it is named in the register. Confirmation remains file-specific and does not establish personal knowledge or wrongdoing.',
      es: 'Si la fuente primaria solicitada confirma la resolución posterior, el órgano legalmente competente podría determinar dentro de sus potestades sus efectos, notificación y firmeza. El candidato registrado no se considera competente por el mero hecho de figurar en el registro. La confirmación sigue siendo específica del expediente y no acredita conocimiento personal ni infracción.'
    };
    ft.if_refuted = {
      en: 'If the primary record refutes this chronology, retain the conflicting order, correct the record and seek assessment by the legally competent organ of any file-specific consequence. The recorded candidate is not treated as competent or required to act by this model.',
      es: 'Si la fuente primaria refuta la cronología, conservar la resolución contraria, corregir el registro y pedir que el órgano legalmente competente valore cualquier consecuencia específica del expediente. Este modelo no considera competente ni obliga a actuar al candidato registrado.'
    };
  }
  const c = graph.coverage;
  c.direct_relationship_count = graph.relationships.length;
  c.direct_relationship_source_verified_pair_count -= 1;
  c.direct_source_assertion_count -= 1;
  c.direct_source_verified_assertion_count -= 1;
  c.classification_counts.DIRECT_PROCEDURAL_EDGE -= 2;
  c.classification_counts.CONTROLLED_CONTEXTUAL_BRIDGE += 2;
  return true;
}
