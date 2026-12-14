# MQTT Implementation

## Binome G3

- **Gueroui Abderrahmane**
- **Bazine Yehya**

## Example

1 broker, 2 subscribers, 1 publisher chaqu'un dans des terminaux different

#### Broker

```bash
cd broker
python broker.py
```

#### Publisher

```bash
cd publisher
python pub.py -u pub1 -P 1234 --api
```

#### Subscribers

```bash
cd subscriber
python sub.py -u sub1 -P 1234 deals/under-5 deals/over-15
```

```bash
cd subscriber
python sub.py -u sub2 -P 1234 deals/5-to-15
```

## How to use

#### Broker

```bash
cd broker
python broker.py
```

#### Publisher

```bash
cd publisher
python pub.py -u username -P password topic
#or
python pub.py -u username -P password --api
```

#### Subscriber

```bash
cd subscriber
python sub.py -u username -P password topic1 topic2 topic3...
```

le fichier **./broker/users.txt** contient la pair **user:mdp**

## Command

### Connect

```bash
CONNECT username password
```

### Subscribe

```bash
SUBSCRIBE topic
```

### Unsubscribe

```bash
UNSUBSCRIBE topic
```

### Publish

```bash
PUBLISH topic payload
```

### Disconnect

```bash
DISCONNECT
```

## Error codes

```bash
1 Wrong command
2 Wrong user or password
```
