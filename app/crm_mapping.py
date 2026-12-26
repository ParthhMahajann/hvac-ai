"""Explicit source-header mapping and bounded CSV validation, without effects."""
import csv
import io

INTEGER_FIELDS={'amount','cost','total','duration','authorized_total'}
BOOLEAN_FIELDS={'consent','optout','allowed','disputed'}
META_FIELDS={'external_id','updated_at','local_id'}

def parse_files(files, entities):
    records=[];errors=[]
    for index,f in enumerate(files,1):
        entity=f['entity'];mapping=f.get('mapping')
        reader=csv.DictReader(io.StringIO(f['csv'].lstrip('\ufeff')),strict=True)
        try:
            headers=reader.fieldnames
            if not headers or len(headers)!=len(set(headers)) or any(not h for h in headers):
                raise ValueError('Unique nonempty column headers required')
            if mapping is None:mapping={h:h for h in headers}
            if not isinstance(mapping,dict) or set(mapping)-set(headers):
                raise ValueError('Mapping must use source column headers')
            targets=[v for v in mapping.values() if v]
            if any(not isinstance(v,str) for v in targets) or len(targets)!=len(set(targets)):
                raise ValueError('Map each target field once')
            allowed=set(entities[entity][2])|META_FIELDS
            if set(targets)-allowed:raise ValueError('Unsupported mapped fields: '+', '.join(sorted(set(targets)-allowed)))
            if not {'external_id','updated_at'}<=set(targets):raise ValueError('Map external_id and updated_at')
            for number,row in enumerate(reader,2):
                if len(records)+len(errors)>=5000:raise ValueError('CSV row limit is 5000')
                try:
                    if None in row or any(v is None for v in row.values()):raise ValueError('Column count differs from header')
                    data={target:row[header] for header,target in mapping.items() if target}
                    external=data.pop('external_id');updated=data.pop('updated_at');local=data.pop('local_id',None)
                    for key,value in list(data.items()):
                        if entity=='billing_evidence' and key in ('authorized_total','invoice_ref') and value=='':
                            # Optional unknown amounts/references are absent, never invented zero/empty FK.
                            data.pop(key);continue
                        if key in INTEGER_FIELDS:
                            if not value or not value.lstrip('-').isdigit():raise ValueError(key+' requires integer cents/minutes; decimal dollars are not converted')
                            data[key]=int(value)
                        if key in BOOLEAN_FIELDS:
                            if value.lower() not in ('true','false'):raise ValueError(key+' requires true or false')
                            data[key]=value.lower()=='true'
                    records.append(dict(entity=entity,external_id=external,updated_at=updated,data=data,**({'local_id':local} if local else {})))
                except (ValueError,TypeError) as exc:errors.append(f'File {index}, CSV row {number}: {exc}')
        except (ValueError,csv.Error) as exc:errors.append(f'File {index}: {exc}')
    return records,errors
