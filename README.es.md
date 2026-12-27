# Routine Manager (Gestor de Rutina)

[English](README.md) | [Português (Brasil)](README.pt-BR.md) | **Español**

## ¿Qué es?

Una skill para organizar tu rutina y tu trabajo dentro de ChatGPT. Conecta Space, carpetas, Pages y chats/proyectos a un centro de operaciones adaptado a tus responsabilidades personales y profesionales.

![Vista ilustrativa del centro de operaciones en ChatGPT](assets/workspace-es.png)

## ¿Por qué?

Las conversaciones sirven para pensar y trabajar, pero las decisiones, próximos pasos, plazos y archivos se dispersan. El centro ofrece una vista compacta de los compromisos sin sustituir las herramientas donde ya viven el trabajo y el conocimiento.

## ¿Cómo funciona?

![Visión general de Gestor de Rutina](assets/workflow-es.png)

| Capa | Propósito |
|---|---|
| Áreas y proyectos | Responsabilidades y resultados concretos |
| Tareas y calendario | Próximas acciones, compromisos y logros |
| Algún día / Quizás | Posibilidades sin compromiso |
| Carpetas de archivos | Entregables reales enlazados a sus proyectos |
| Gobernanza | Convenciones acordadas y seguimiento verificado |
| Módulos opcionales | Formación, publicaciones, capacidades y transferencia de conocimiento |

En el primer uso, tu asistente propone tu propia estructura y pide aprobación antes de crear recursos. Empieza en blanco o autoriza fuentes específicas de contexto. Se comparten las plantillas visuales y el método; los datos privados, permisos y enlaces son tuyos. No se programa nada por defecto.

## ¿Cómo lo uso?

1. [Descarga el ZIP instalable](https://github.com/FelipeRamon123/routine-manager/releases/tag/v1.0.0) y súbelo a una conversación de ChatGPT con acceso a Plugin Creator y Pages nativas. Pide instalar el plugin.
2. Invoca **Routine Manager**: "Ayúdame a configurar mi centro de operaciones según mis responsabilidades. Propón la estructura primero y deja que apruebe las fuentes y el plan".
3. Aprueba el plan concreto. El asistente comprueba los recursos existentes, crea solo los módulos elegidos y devuelve los enlaces a tu centro.
4. Después, di "Registra esta tarea", "Actualiza el proyecto", "Registra esta sesión de estudio" o "Revisa mi centro".

En Codex, la configuración de invocación explícita desactiva la selección automática. Otros entornos pueden ofrecer controles distintos. Después de la configuración puede proponer una revisión diaria de plazos u otro seguimiento periódico pertinente. Con autorización separada y soporte de programación, la revisión puede actualizar el centro a partir de fuentes autorizadas y notificar cambios relevantes.

### Entornos

- ChatGPT / Dot: Pages y carpetas nativas si las capacidades están disponibles; de lo contrario, alternativa textual o portátil.
- Codex y agentes locales: carpeta Agent Skills y motor Python sin conexión opcional.
- Otros entornos: formato compatible, con persistencia y permisos comprobados en la instalación.

### Inicio local

Python 3.10+ sin dependencias externas. Desde `skills/routine-manager`, configura una copia de `assets/config.example.json` y elige un directorio nuevo.

```sh
python scripts/center.py plan --root ./my-center --config assets/config.example.json --output plan.json
# Revisa plan.json y usa el approval_hash aprobado:
python scripts/center.py apply --root ./my-center --plan plan.json --approve YOUR_APPROVED_HASH
python scripts/center.py audit --root ./my-center
```

Abre `my-center/index.html`. El asistente actualiza registros con el contrato y la revisión vigente; no hay comandos de eliminación ni programación.

[Instrucciones de la skill](skills/routine-manager/SKILL.md) · [Adaptadores](skills/routine-manager/references/hosts.md) · [Referencias](REFERENCES.md)

[Licencia MIT](LICENSE) · Versión 1.0.0
