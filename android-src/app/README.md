# Frontend Source

Source for android frontend.
todo! explain what is going on properly 

Select/ open android-src as Android Studio as root

## Formatting

### Static analysis
```bash
./gradlew detekt
```

### Linting
```bash
./gradlew ktlintFormat
```

## Tests

```bash
./gradlew test
```


## CI/CD

CI/CD checks

- tests
- linting (`ktlintCheck`)
- static (`detekt`)

on push + pr request to [`staging`](https://github.com/Iliketrainshmm/softeng-volunteering/tree/staging) and [`main`](https://github.com/Iliketrainshmm/softeng-volunteering) branches. 

