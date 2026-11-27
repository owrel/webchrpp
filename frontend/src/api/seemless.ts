import { connector } from "seemlessts";

import type { ConstraintDefinition } from "../constraints";

export class SeemlessProgram {
    private cls_name: string = "SeemlessProgram";
    private instance_id: string | null = null;
    private ready: Promise<void>;
    private watchers = new Map<string, Set<(value: unknown) => void>>();
    private stopWatchers: (() => void) | null = null;

    constructor(
        name: string | null,
        folder: string | null,
        use_cache: boolean,
        compile_on: "first_post" | "rule" | "compile",
        max_history: number,
        auto_reset_rules: boolean,
        builtin_rules_activation: boolean,
        restore_state_on_recompile: boolean,
    ) {
        this.ready = connector
            .send({
                kind: "constructor",
                cls_name: this.cls_name,
                instance_id: null,
                member: "__init__",
                params: [
                    ["name", name],
                    ["folder", folder],
                    ["use_cache", use_cache],
                    ["compile_on", compile_on],
                    ["max_history", max_history],
                    ["auto_reset_rules", auto_reset_rules],
                    ["builtin_rules_activation", builtin_rules_activation],
                    ["restore_state_on_recompile", restore_state_on_recompile],
                ],
            })
            .then((result) => {
                this.instance_id = result as string;
            });
    }

    async activate_rules(): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "activate_rules",
            params: [],
        });
    }

    async add_rule_source(source: string): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "add_rule_source",
            params: [["source", source]],
        });
    }

    async chr(include_builtins: boolean): Promise<string> {
        await this.ready;
        const result = await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "chr",
            params: [["include_builtins", include_builtins]],
        });
        return result as string;
    }

    async clear_cache(): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "clear_cache",
            params: [],
        });
    }

    async clear_constraints(): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "clear_constraints",
            params: [],
        });
    }

    async clear_rules(): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "clear_rules",
            params: [],
        });
    }

    async clear_store(): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "clear_store",
            params: [],
        });
    }

    async compile_program(restore_previous_state: boolean): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "compile_program",
            params: [["restore_previous_state", restore_previous_state]],
        });
    }

    async constraint_definitions(): Promise<ConstraintDefinition[]> {
        await this.ready;
        const result = await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "constraint_definitions",
            params: [],
        });
        return result as ConstraintDefinition[];
    }

    async failed(): Promise<boolean> {
        await this.ready;
        const result = await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "failed",
            params: [],
        });
        return result as boolean;
    }

    async get_activation_state(): Promise<boolean> {
        await this.ready;
        const result = await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "get_activation_state",
            params: [],
        });
        return result as boolean;
    }

    async get_traces(): Promise<string> {
        await this.ready;
        const result = await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "get_traces",
            params: [],
        });
        return result as string;
    }

    async parse_source(source: string): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "parse_source",
            params: [["source", source]],
        });
    }

    async post_constraint(name: string, args: any[]): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "post_constraint",
            params: [
                ["name", name],
                ["args", args],
            ],
        });
    }

    async reset_program(): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "reset_program",
            params: [],
        });
    }

    async store_texts(include_builtins: boolean): Promise<string[]> {
        await this.ready;
        const result = await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "store_texts",
            params: [["include_builtins", include_builtins]],
        });
        return result as string[];
    }

    async suppress_rules(): Promise<void> {
        await this.ready;
        await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "suppress_rules",
            params: [],
        });
    }

    async to_chrpp(include_builtins: boolean): Promise<string> {
        await this.ready;
        const result = await connector.send({
            kind: "method",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "to_chrpp",
            params: [["include_builtins", include_builtins]],
        });
        return result as string;
    }

    get headers(): Promise<string[]> {
        return this.ready.then(async () => {
            const result = await connector.send({
                kind: "property",
                cls_name: this.cls_name,
                instance_id: this.instance_id,
                member: "headers",
                params: [],
            });
            return result as string[];
        });
    }

    private async watch(
        member: string,
        callback: (value: unknown) => void,
    ): Promise<() => void> {
        await this.ready;

        if (this.stopWatchers === null) {
            this.stopWatchers = connector.onUpdate((update) => {
                if (update.instance_id !== this.instance_id) {
                    return;
                }

                const listeners = this.watchers.get(update.member);

                if (listeners === undefined) {
                    return;
                }

                for (const listener of listeners) {
                    listener(update.value);
                }
            });
        }

        let listeners = this.watchers.get(member);

        if (listeners === undefined) {
            listeners = new Set();
            this.watchers.set(member, listeners);
        }

        listeners.add(callback);

        const value = await connector.send({
            kind: "subscribe",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member,
            params: [],
        });

        callback(value);

        return () => {
            listeners.delete(callback);
            void connector.send({
                kind: "unsubscribe",
                cls_name: this.cls_name,
                instance_id: this.instance_id,
                member,
                params: [],
            });
        };
    }

    async watchHeaders(
        callback: (value: string[]) => void,
    ): Promise<() => void> {
        return this.watch("headers", (value) => callback(value as string[]));
    }

    async release(): Promise<void> {
        await this.ready;

        if (this.stopWatchers !== null) {
            this.stopWatchers();
            this.stopWatchers = null;
        }

        await connector.send({
            kind: "release",
            cls_name: this.cls_name,
            instance_id: this.instance_id,
            member: "",
            params: [],
        });
        this.instance_id = null;
    }
}
