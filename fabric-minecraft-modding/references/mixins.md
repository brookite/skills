# Mixins: short practical guide

Sources, for depth and exact syntax:
- Fabric docs: https://docs.fabricmc.net/develop/mixins/bytecode (bytecode, descriptors, locals) and `/develop/mixins/accessors`. Search the sitemap for newer mixin pages.
- Fabric Wiki tutorials: https://wiki.fabricmc.net/tutorial:mixin_introduction (index of the `@Inject`, redirectors, tips, examples and export pages). These pages are partly outdated and their examples use Yarn names.
- MixinExtras wiki, one page per injector: https://github.com/LlamaLad7/MixinExtras/wiki
- Mixin wiki: https://github.com/SpongePowered/Mixin/wiki

## The model

- A mixin class is merged into the **bytecode** of its target class before that class loads. The mixin class does not exist at runtime, so never instantiate it or reference it as a type, except accessor interfaces. You target bytecode, not decompiled source: lambdas, inner classes, merged `if` branches and compiler-generated code look different there.
- Register every mixin class in `<modid>.mixins.json` (`package`, plus the `mixins`, `client` and `server` arrays). A client-only target in `mixins` crashes the dedicated server.
- Fabric Loader bundles **MixinExtras**. Prefer its injectors because they **chain**: several mods can modify the same spot. `@Redirect`, `@ModifyConstant` and `@Overwrite` replace code, so only one mod can win, and that breaks compatibility. Use them only when incompatibility is the intent.
- Pre-26.1: write names in the dev mapping set; Loom's refmap translates them, and targets outside Minecraft need `remap = false`. 26.1+: write the real names, with no refmap or `remap`.

## Choose the tool

| Goal | Tool |
|---|---|
| Run extra code at the start or end of a method, or before or after a call | `@Inject` (`HEAD`, `TAIL`, `RETURN`, `INVOKE` + `shift`) |
| Return early or cancel the method | `@Inject(cancellable = true)` + `ci.cancel()` / `cir.setReturnValue(...)`. Only when skipping the whole rest of the method is really what you want |
| Change the method's return value | `@ModifyReturnValue` |
| Change the result of a call, field read, constant or other expression | `@ModifyExpressionValue` |
| Change one argument passed to a call | `@ModifyArg` (or `@ModifyArgs` for several) |
| Skip a void call under a condition | `@WrapWithCondition` |
| Surround or replace one call while still calling the original | `@WrapOperation` (call `original.call(...)`) |
| Surround the whole method | `@WrapMethod` |
| Change the object a call is made on | `@ModifyReceiver` |
| Read or write a local variable | `@Local` on a handler parameter (`LocalRef` to write), or `@ModifyVariable` |
| Pass a value between two injectors in the same method | `@Share` |
| Use private fields or methods of the target | `@Shadow` inside the mixin, or an `@Accessor` / `@Invoker` interface |
| Add a field, method or interface to the target | `@Unique` members prefixed `modid$`, plus an interface implemented by the mixin (cast `(Iface) (Object) target`), or interface injection with a class tweaker |

## Targeting

- `method`: the name, or the name plus descriptor when the method is overloaded, for example `"tick(Lnet/minecraft/world/level/Level;)V"`. Constructors are `<init>` and static initialisers `<clinit>`.
- `@At` values: `HEAD`, `RETURN` (every return), `TAIL` (the last return), `INVOKE` and `FIELD` (with `target = "Lowner;name(desc)ret"`), `NEW`, `CONSTANT`, `JUMP`, and `MIXINEXTRAS:EXPRESSION`.
- When a target appears more than once, narrow it with `ordinal`, or better with `slice = @Slice(from = @At(...), to = @At(...))`. Ordinals break as soon as the method changes.
- **MixinExtras Expressions** (`@Definition` + `@Expression("...")`) match Java-like code patterns such as `this.health <= 0`. They are the most precise and least brittle option for awkward spots. Check that the bundled MixinExtras version supports them (see their setup page).
- Descriptors: `I` int, `Z` boolean, `J` long, `F` float, `D` double, `V` void, `[` array, `Lpkg/Class;` objects, and `Outer$Inner` for nested classes.

## Hard cases

- **Inner and anonymous classes**: `@Mixin(targets = "pkg.Outer$Inner")`. An inner (non-static) class's constructor takes the outer instance as its first parameter. Anonymous classes are `Outer$1`, `Outer$2` in declaration order, so confirm in the bytecode.
- **Lambdas** compile to synthetic methods (`lambda$outerMethod$0`, or `method_NNNN` in pre-26.1 intermediary). Find the name in the bytecode, then target that method.
- **No bytecode spot for your source line**, for example after nested `if`s that jump to the same label: target a neighbouring instruction, wrap the condition (`@ModifyExpressionValue` on the check), or use an Expression.
- **`this` inside the mixin**: `((Target) (Object) this)`. Make the mixin class `abstract` and extend the target's superclass, so inherited methods and `@Shadow abstract` declarations need no dummy bodies.
- **Final classes** cannot be cast to an accessor directly: cast through `(Object)` first. Overriding final methods or subclassing final classes needs access widening, not mixins.
- **Static targets** need `static` handlers. The handler's parameters are the target's parameters (optional for `@Inject`) followed by `CallbackInfo` or `CallbackInfoReturnable<R>`.
- **Locals**: pre-26.1, `@Local` can match only by type, ordinal or index, which is brittle. 26.1+ code keeps local names, so match by name. When a `@WrapOperation` or `@ModifyExpressionValue` can hand you the value directly, prefer that over capturing locals.
- **Another mod already changed the target**: read the transformed class (see below), raise or lower `priority` only as a last resort, and prefer chaining injectors so both mods apply.

## Check before trusting a mixin

- Read the target in this version's sources, and its bytecode when the target is subtle: `javap -c -p -classpath <minecraft-jar> net.minecraft.path.ClassName`. The jar is in the Loom cache.
- Run with `-Dmixin.debug.export=true` and read the result in `.mixin.out/` under the run directory. `-Dmixin.debug.verbose=true` logs every application.
- Cover the modified behaviour with a game test ([recipe-gametest.md](recipe-gametest.md)). A mixin that applies but injects in the wrong place only shows up at runtime.
- Failure messages and their causes are covered in [debugging.md](debugging.md).
