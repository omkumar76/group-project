def schedule(payload):
    algorithm=str(payload.get('algorithm','FCFS')).upper().replace(' ','_')
    if algorithm not in {'FCFS','SJF','PRIORITY','ROUND_ROBIN','RR'}: raise ValueError('Supported algorithms: FCFS, SJF, Priority, Round Robin')
    raw=payload.get('processes')
    if not isinstance(raw,list) or not raw: raise ValueError('processes must be a non-empty array')
    jobs=[]
    for i,p in enumerate(raw):
        try: arrival=int(p.get('arrival',0)); burst=int(p.get('burst',0)); priority=int(p.get('priority',1))
        except (TypeError,ValueError): raise ValueError('Arrival, burst and priority must be integers')
        if arrival<0 or burst<=0 or priority<1: raise ValueError('Arrival must be >= 0, burst > 0 and priority >= 1')
        jobs.append({'id':p.get('id',i+1),'arrival':arrival,'burst':burst,'remaining':burst,'priority':priority,'order':i})
    time=0; completed=[]; gantt=[]
    def append(p,start,end):
        if gantt and gantt[-1]['process_id']==p['id'] and gantt[-1]['end']==start: gantt[-1]['end']=end
        else: gantt.append({'process_id':p['id'],'start':start,'end':end})
    if algorithm in {'FCFS','SJF','PRIORITY'}:
        pending=jobs[:]
        while pending:
            ready=[p for p in pending if p['arrival']<=time]
            if not ready: time=min(p['arrival'] for p in pending); ready=[p for p in pending if p['arrival']<=time]
            if algorithm=='FCFS': ready.sort(key=lambda p:(p['arrival'],p['order']))
            elif algorithm=='SJF': ready.sort(key=lambda p:(p['burst'],p['arrival'],p['order']))
            else: ready.sort(key=lambda p:(p['priority'],p['arrival'],p['order']))
            p=ready[0]; start=time; time+=p['burst']; p['completion']=time; p['turnaround']=time-p['arrival']; p['waiting']=p['turnaround']-p['burst']; append(p,start,time); completed.append(p); pending.remove(p)
    else:
        try: q=int(payload.get('quantum',1))
        except (TypeError,ValueError): raise ValueError('quantum must be a positive integer')
        if q<=0: raise ValueError('quantum must be a positive integer')
        pending=sorted(jobs,key=lambda p:(p['arrival'],p['order'])); queue=[]
        while pending or queue:
            if not queue and pending and time<pending[0]['arrival']: time=pending[0]['arrival']
            while pending and pending[0]['arrival']<=time: queue.append(pending.pop(0))
            p=queue.pop(0); start=time; run=min(q,p['remaining']); time+=run; p['remaining']-=run; append(p,start,time)
            while pending and pending[0]['arrival']<=time: queue.append(pending.pop(0))
            if p['remaining']: queue.append(p)
            else: p['completion']=time; p['turnaround']=time-p['arrival']; p['waiting']=p['turnaround']-p['burst']; completed.append(p)
    completed.sort(key=lambda p:p['order'])
    n=len(completed)
    return {'algorithm':algorithm,'gantt':gantt,'results':[{'id':p['id'],'arrival':p['arrival'],'burst':p['burst'],'priority':p['priority'],'completion':p['completion'],'turnaround':p['turnaround'],'waiting':p['waiting']} for p in completed], 'average_waiting_time':sum(p['waiting'] for p in completed)/n,'average_turnaround_time':sum(p['turnaround'] for p in completed)/n}
