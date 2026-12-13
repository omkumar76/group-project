def allocate(data):
    blocks=data.get('blocks'); processes=data.get('processes'); method=str(data.get('algorithm','First Fit')).strip().lower()
    if method not in {'first fit','best fit','worst fit'}: raise ValueError('Algorithm must be First Fit, Best Fit or Worst Fit')
    if not isinstance(blocks,list) or not isinstance(processes,list): raise ValueError('blocks and processes must be arrays')
    try: free=[int(x) for x in blocks]; sizes=[int(x) for x in processes]
    except (TypeError,ValueError): raise ValueError('Block and process sizes must be integers')
    if any(x<0 for x in free+sizes): raise ValueError('Sizes cannot be negative')
    results=[]
    for i,size in enumerate(sizes):
        candidates=[(v,j) for j,v in enumerate(free) if v>=size]
        if not candidates: results.append({'process':f'P{i+1}','size':size,'block':None,'status':'Not Allocated'}); continue
        if method=='first fit': chosen=candidates[0]
        elif method=='best fit': chosen=min(candidates)
        else: chosen=max(candidates)
        remaining,index=chosen; free[index]-=size
        results.append({'process':f'P{i+1}','size':size,'block':index+1,'status':'Allocated','remaining_in_block':free[index]})
    return {'algorithm':method.title(),'allocations':results,'remaining_blocks':free,'total_free_memory':sum(free),'largest_free_block':max(free,default=0),'external_fragmentation':sum(free)-max(free,default=0)}
