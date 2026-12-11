# Sid Allocation

**Mission statement**: a working group to self organize sid ranges for the benefit of users


| SID Range           | Organization          | Note                                                                                                                                                       |
| :-                  | :-                    | :-                                                                                                                                                         |
| 1000000-1999999     | local                 | Reserved for Local Use - Put your custom rules in this range to avoid conflicts                                                                            |
| 2000000-2103999     | Emerging Threats      | [Emerging Threats Open](https://community.emergingthreats.net/)                                                                                            |
| 2200000-2299999     | OISF                  | Suricata Engine Events                                                                                                                                     |
| 2400000-2609999     | Emerging Threats      | [Emerging Threats Open](https://community.emergingthreats.net/)                                                                                            |
| 2610000-2619999     | Travis Green          | [Hunting Ruleset](https://github.com/travisbgreen/hunting-rules)                                                                                           |
| 2700000-2799999     | Emerging Threats      | [Emerging Threats](https://doc.emergingthreats.net/bin/view/Main/SidAllocation)                                                                            |
| 2800000-2899999     | Emerging Threats      | [Emerging Threats Pro](https://doc.emergingthreats.net/bin/view/Main/SidAllocation)                                                                        |
| 3000000-3099999     | Corelight             | [Corelight Github](https://github.com/corelight/)                                                                                                          |
| 3100000-3199999     | Stamus Networks       | [Stamus Networks Detection](https://stamus-networks.com)                                                                                                   |
| 3200000-3299999     | DCSO                  | [DCSO CyTec](https://medium.com/@DCSO_CyTec), [DCSO Github](https://github.com/DCSO/suricata-rules)                                                        |
| 3300000-3399999     | Pawpatrules           | [PAW Patrules](https://pawpatrules.fr/)                                                                                                                    |
| 3400000-3499999     | Aleksi Bovellan       | [NMAP Ruleset](https://github.com/aleksibovellan/opnsense-suricata-nmaps)                                                                                  |
| 3500000-3509999     | The Hunters Ledger    | [The Hunters Ledger](https://the-hunters-ledger.com/) - Community threat-intelligence Suricata feed (CC BY 4.0)                                            |
| 3510000-3519999     | OffSeq                | [Mirage Feed](https://github.com/offseq/mirage-feed) - OffSeq honeypot threat-intel feed (CC BY 4.0)                                                       |
| 3520000-3529999     | NetAPI                | [NetAPI](https://netapi.com/) - Compromised IPs, phishing domains, and malware sinkhole data (CC BY 4.0)                                                   |
| 3600000-3609999     | Echap                 | [Echap Stalkerware Indicators](https://github.com/AssoEchap/stalkerware-indicators)                                                                        |
| 3700000-3799999     | DERSec                | [DERSec](https://dersec.io)                                                                                                                                |
| 3800000-3819999     | ThreatDefence         | [Agentic Attack Detections](https://github.com/ThreatDefence/agentic-attack-detections)                                                                    |
| 4000000-4099999     | ExtraHop              | [ExtraHop IDS](https://www.extrahop.com/solutions/security/ids/)                                                                                           |
| 4100000-4199999     | BI.ZONE               | [BI.ZONE SOC](https://bi.zone/eng/catalog/services/soc/), [rules](https://github.com/bi-zone/detection-rules)                                              |
| 4200000-4299999     | Vectra AI             | [Vectra AI](https://www.vectra.ai/)                                                                                                                        |
| 5000000-5000213     | Etnetera a.s.         | [Etnetera aggressive IP blacklist](https://security.etnetera.cz/feeds/etn_aggressive.rules)                                                                |
| 6000000-6099999     | Julioliraup           | [Antiphishing](https://github.com/julioliraup/Antiphishing)                                                                                                |
| 7000000-7009999     | James Brine           | [James Brine](https://jamesbrine.com.au/) - honeypot-derived CVE exploitation rules ([jb-suricata-rules](https://github.com/referefref/jb-suricata-rules)) |
| 8000000-8003000     | CrowdStrike           | [CrowdStrike](https://www.crowdstrike.com/products/faq/) - reported usage, pending validation                                                              |
| 9000000-9009999     | Whatoblock            | [Whatoblock IP threat feeds](https://whatoblock.com/blocklist-integrations#suricata)                                                                       |
| 9555000-9954999     | Wybot SAS             | [Wybot Cybersecurity](https://www.wybot-cybersecurite.com/)                                                                                                |
| 9955000-9959999     | Pb-22                 | [Pb-22 Open Suricata feed](https://github.com/Pb-22/Network_Detections/tree/main/feed) - BSD-3-Clause                                                      |
| 10000000-11999999   | Positive Technologies | [PT Security Attack Detection Team ruleset](https://github.com/ptresearch/AttackDetection#sid-range)                                                       |
| 12000000-12999999   | IPFire                | [IPFire Domain Block List](https://www.ipfire.org/dbl/)                                                                                                    |
| 27990000-27999999   | jpgview               | [DOH Rules](https://raw.githubusercontent.com/jpgpi250/piholemanual/master/DOH/DOH.rules)                                                                  |
| 80000000-89999999   | Abuse.ch              | [URLhaus](https://urlhaus.abuse.ch/) - sid is 80863100 + URLhaus URL id                                                                                    |
| 90000000-99999999   | Abuse.ch              | [ThreatFox](https://threatfox.abuse.ch/) - sid is 90000000 + ThreatFox IOC id                                                                              |
| 100000000-199999999 | Emerging Threats      | [Emerging Threats](https://doc.emergingthreats.net/bin/view/Main/SidAllocation)                                                                            |
| 222000000-222999999 | Second Security       | [Second Security](https://second.security)                                                                                                                 |
| 900500000-900699999 | Abuse.ch              | [Feodo Tracker](https://feodotracker.abuse.ch/) - standard and aggressive rulesets                                                                         |
| 902200000-906200096 | Abuse.ch              | [SSLBL](https://sslbl.abuse.ch/) - SSL certificate, SSL IP and JA3 rulesets                                                                                |
