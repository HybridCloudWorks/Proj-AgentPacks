# Communication matrix

A communication matrix lists every flow of a diagram as a row a network or security reviewer can check. A DETAILED diagram with eight or more flows needs one.

## Producing it

```text
python scripts/check_visual.py --matrix FILE [--page KEY] [--json]
```

| Column | Taken from |
|---|---|
| Page | The page's `diagram` id, or `#N` by position when the page has no usable id |
| Edge | The edge's cell ID |
| Source, Destination | The labels of the cells the edge is attached to, or the cell ID when a cell has no label; `(unattached)` for a free end |
| Direction | The edge's arrowheads: `->`, `<-`, `<->` or `--` |
| Label | The edge's own label and its label cells |
| Protocol | A protocol name found in the label |
| Port | A port the label states: a number after a protocol name (`HTTPS 443`, `TCP/5432`), after the word port, before `/tcp` or `/udp`, or attached to a host (`db.internal:5432`). Lists and ranges are kept (`80, 443`, `8000-8100`). A duration, a time, a ratio, a percentage, a CIDR prefix, a protocol version (`TLS 1.3`, `MQTT 5`), an HTTP status code (`HTTP 404`) a number after ICMP or BGP, a count (`Kafka 3 brokers`, `UDP 1500 MTU`) or a product year (`SQL 2019`) is not a port |

Protocol and port are read from the edge's label and from nowhere else. Where none is recognised in the label, the cell reads `not stated`; the Label column always shows what was written, so a wording the script does not recognise is still in front of the reader. The reading is of text, not of meaning, and it leans towards `not stated`: a port followed by a plural noun or by a word that is also a unit (`HTTPS 443 metrics`, `HTTPS 443 min TLS 1.2`) is not reported. Write the port next to its protocol and put other numbers elsewhere in the label, and read the Port column against the Label column before the matrix is delivered.

## The rule for protocols and ports

Nothing in the matrix or on the diagram is derived from the kind of service at either end. A database does not imply a port; a load balancer does not imply HTTPS.

A protocol or a port may be written only when one of these states it:

1. The user or the requirement.
2. The infrastructure code or configuration the diagram was derived from: a listener, a security rule, a connection string's scheme.
3. A value the user confirmed when asked.

When none does, keep `not stated`, and list the open rows as questions in the hand-off. A reviewer who sees `not stated` knows what to ask; a reviewer who sees an invented `443` does not.

## Completing a row

The matrix is generated from the diagram, so a row is completed by correcting the diagram: `set_label` on that edge, under the change manifest, with the stated protocol and port. Run `--matrix` again. Do not edit the generated table by hand: the diagram and its matrix must say the same thing.

## Delivering it

- Save the output beside the diagram, for example `<diagram-name>.matrix.md`.
- Name it in the diagram: a note or legend entry whose text contains "communication matrix" and the file's name. In an existing diagram that note is an added cell and needs its manifest entry.
- Columns the diagram cannot supply, such as an owner, a firewall rule ID or a data classification, are added by the people who hold that information. Leave them empty; do not fill them from inference.
