# MQTT Implementation

## How to use

```bash
python pub.py username pasword topic

python sub.py username password topic1 topic2 ...
```

le fichier **./broker/users.txt** contient la pair user:mdp

## Command

### Connect

Connection avec le broker

**Syntax**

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
