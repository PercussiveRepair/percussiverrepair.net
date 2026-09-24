---
title: "Saltstack Monitoring"
date: 2014-02-15
tags: ["saltstack", "monitoring"]
---

I [spoke recently](https://www.youtube.com/watch?v=IWvZgdLyfaI&noredirect=1) at the Februrary London DevOps meetup about my adventures with solo DevOps and the [SaltStack](https://github.com/saltstack) config management system ( [Slides](https://docs.google.com/presentation/d/1DPbapT2kxd7UrHvbLr_Eo02Y-F8OSB6vSQq8ArSOI8o/edit?usp=sharing) )

One of the other talks at the meetup, [Stop Using Nagios](https://www.youtube.com/watch?v=Q9BagdHGopg) by Andy Sykes from Forward3D ([@supersheep](https://twitter.com/supersheep)) got me thinking about using [Salt](https://github.com/saltstack) as the core component of a distributed monitoring system. I believe it fits the mould very well:

  - It has an established, secure and most importantly, fast, master-minion setup
  - It has built in [scheduling](https://docs.saltproject.io/en/latest/topics/jobs/index.html) capability both for the master and separately for the minions.
  - It already has built in support for piping whatever comes back from your minion status checks into [Graphite](https://graphiteapp.org/) for graphing and MySQL/Postgres/SQlite or Cassandra/Mongo/Redis/Couch for storage/trending etc in its [Returners](https://docs.saltproject.io/en/latest/ref/returners/index.html)
  - It can act on event on the minions using it’s [Events](https://docs.saltproject.io/en/latest/topics/event/index.html) and [Reactor](https://docs.saltproject.io/en/latest/topics/reactor/index.html) systems

Some other interesting work has already been done in prototypes of [Salt modules to run NPRE checks](https://hveem.no/salt-icinga-nrpe-replacement) on minions.

And there are plenty of [Graphite Dashboards](https://web.archive.org/web/2014/http://dashboarddude.com/blog/2013/01/23/dashboards-for-graphite/) that could be co-opted and built upon to provide other views of check data, not to mention Salt’s experimental [Halite](https://github.com/saltstack/halite) which may have possibilities as another UI facet.

I’ve started doing some testing of my own on this, but I’d be very interested in feedback.
