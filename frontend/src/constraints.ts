export interface ConstraintDefinition {
    name: string;
    types: string[];
}

export interface ConstraintInstance {
    name: string;
    args: string;
    text: string;
}

export function parseConstraintArgs(value: string): unknown[] {
    const args: unknown[] = [];

    for (const raw of value.split(",")) {
        const item = raw.trim();

        if (item === "") {
            continue;
        }

        if (item === "true") {
            args.push(true);
        } else if (item === "false") {
            args.push(false);
        } else if (!Number.isNaN(Number(item))) {
            args.push(Number(item));
        } else {
            args.push(item);
        }
    }

    return args;
}

export function parseConstraintInstance(text: string): ConstraintInstance {
    const match = /^([A-Za-z_][A-Za-z0-9_]*)\s*(?:\(([\s\S]*)\))?$/.exec(
        text.trim(),
    );

    if (match === null) {
        return { name: text.trim(), args: "", text };
    }

    return { name: match[1], args: (match[2] ?? "").trim(), text };
}
