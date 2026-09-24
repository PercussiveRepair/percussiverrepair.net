---
title: "CloudWatchr for AWS Instances"
date: 2014-01-13
tags: ["aws", "cloudwatch"]
---

For some time I’ve been using [Cloudwatch](https://aws.amazon.com/cloudwatch/) as a supplement to my other graphing and monitoring packages, but I finally got tired of the poor UI and lack of customisation. I had seen and tested some other GitHub releases that seemed like they may do the trick to allow me to run my own CW graphs but none had the features I required. So i wrote my own.

Based on [aws-cloudchart](https://github.com/manuskc/aws-cloudchart) I have built a set of tools that will give a much better at-a-glance insight into your AWS EC2, RDS and ELB instances.

Take a look here: <https://github.com/PercussiveRepair/CloudWatchr>

The code should be fairly easy to follow and it uses the older AWS PHP-SDK v 1.62 as it’s base interface with the Amazon Cloudwatch API. And all it needs is a set of IAM creds. Feel free to fork and improve.
