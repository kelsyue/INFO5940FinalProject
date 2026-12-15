def status(log, model, feed, backup, queue):
    return dict(
        protected=log.healthy,
        model=model,
        feed=feed,
        backup=backup,
        queue=queue,
        alerts=sorted(log.alerts.flags),
    )
