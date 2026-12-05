.class public final Lcom/apkvision/mc4av/Gamepad;
.super Ljava/lang/Object;
.source "Gamepad.java"


# static fields
.field private static final DEAD:F = 0.15f

.field private static final EVENTS:Ljava/util/concurrent/ConcurrentLinkedQueue;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/concurrent/ConcurrentLinkedQueue<",
            "[I>;"
        }
    .end annotation
.end field

.field private static final EV_KEY_DOWN:I = 0x0

.field private static final EV_KEY_UP:I = 0x1

.field private static final EV_MODE:I = 0x2

.field private static final MODE:I = 0x6

.field private static final PRESS:F = 0.5f

.field private static final RELEASE:F = 0.35f

.field private static final TAG:Ljava/lang/String; = "MC4"

.field private static volatile active:Z

.field private static down:Z

.field private static volatile engineMode:I

.field private static held:[I

.field private static l2:Z

.field private static left:Z

.field private static volatile leftX:F

.field private static volatile leftY:F

.field private static pendingMode:I

.field private static r2:Z

.field private static right:Z

.field private static volatile rightX:F

.field private static volatile rightY:F

.field private static up:Z


# direct methods
.method static constructor <clinit>()V
    .locals 1

    .line 49
    new-instance v0, Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-direct {v0}, Ljava/util/concurrent/ConcurrentLinkedQueue;-><init>()V

    sput-object v0, Lcom/apkvision/mc4av/Gamepad;->EVENTS:Ljava/util/concurrent/ConcurrentLinkedQueue;

    .line 54
    const/4 v0, -0x1

    sput v0, Lcom/apkvision/mc4av/Gamepad;->pendingMode:I

    return-void
.end method

.method private constructor <init>()V
    .locals 0

    .line 59
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method static synthetic access$000()Z
    .locals 1

    .line 39
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->active:Z

    return v0
.end method

.method static synthetic access$100()Z
    .locals 1

    .line 39
    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->anyController()Z

    move-result v0

    return v0
.end method

.method static synthetic access$200()Z
    .locals 1

    .line 39
    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->forced()Z

    move-result v0

    return v0
.end method

.method static synthetic access$300(Z)V
    .locals 0

    .line 39
    invoke-static {p0}, Lcom/apkvision/mc4av/Gamepad;->setActive(Z)V

    return-void
.end method

.method private static anyController()Z
    .locals 5

    .line 111
    invoke-static {}, Landroid/view/InputDevice;->getDeviceIds()[I

    move-result-object v0

    array-length v1, v0

    const/4 v2, 0x0

    move v3, v2

    :goto_0
    if-ge v3, v1, :cond_1

    aget v4, v0, v3

    .line 112
    invoke-static {v4}, Landroid/view/InputDevice;->getDevice(I)Landroid/view/InputDevice;

    move-result-object v4

    invoke-static {v4}, Lcom/apkvision/mc4av/Gamepad;->isController(Landroid/view/InputDevice;)Z

    move-result v4

    if-eqz v4, :cond_0

    const/4 v0, 0x1

    return v0

    .line 111
    :cond_0
    add-int/lit8 v3, v3, 0x1

    goto :goto_0

    .line 114
    :cond_1
    return v2
.end method

.method public static attach(Landroid/app/Activity;)V
    .locals 3

    .line 68
    const/4 v0, 0x0

    sput-boolean v0, Lcom/apkvision/mc4av/Gamepad;->active:Z

    .line 69
    const-string v0, "input"

    invoke-virtual {p0, v0}, Landroid/app/Activity;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object p0

    check-cast p0, Landroid/hardware/input/InputManager;

    .line 70
    if-nez p0, :cond_0

    return-void

    .line 71
    :cond_0
    new-instance v0, Lcom/apkvision/mc4av/Gamepad$1;

    invoke-direct {v0}, Lcom/apkvision/mc4av/Gamepad$1;-><init>()V

    new-instance v1, Landroid/os/Handler;

    .line 77
    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v2

    invoke-direct {v1, v2}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    .line 71
    invoke-virtual {p0, v0, v1}, Landroid/hardware/input/InputManager;->registerInputDeviceListener(Landroid/hardware/input/InputManager$InputDeviceListener;Landroid/os/Handler;)V

    .line 78
    return-void
.end method

.method private static axis(ZFI)Z
    .locals 3

    .line 218
    const/4 v0, 0x1

    const/4 v1, 0x0

    if-eqz p0, :cond_0

    const v2, 0x3eb33333    # 0.35f

    cmpl-float p1, p1, v2

    if-lez p1, :cond_1

    goto :goto_0

    :cond_0
    const/high16 v2, 0x3f000000    # 0.5f

    cmpl-float p1, p1, v2

    if-lez p1, :cond_1

    :goto_0
    goto :goto_1

    :cond_1
    move v0, v1

    .line 219
    :goto_1
    if-eq v0, p0, :cond_2

    invoke-static {p2, v0}, Lcom/apkvision/mc4av/Gamepad;->key(IZ)V

    .line 220
    :cond_2
    return v0
.end method

.method private static forced()Z
    .locals 6

    .line 83
    const/4 v0, 0x0

    :try_start_0
    const-string v1, "android.os.SystemProperties"

    invoke-static {v1}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object v1

    .line 84
    const-string v2, "1"

    const-string v3, "get"

    const/4 v4, 0x1

    new-array v4, v4, [Ljava/lang/Class;

    const-class v5, Ljava/lang/String;

    aput-object v5, v4, v0

    invoke-virtual {v1, v3, v4}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;

    move-result-object v1

    const-string v3, "debug.mc4.gamepad"

    filled-new-array {v3}, [Ljava/lang/Object;

    move-result-object v3

    const/4 v4, 0x0

    invoke-virtual {v1, v4, v3}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v1

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    return v0

    .line 85
    :catch_0
    move-exception v1

    .line 86
    return v0
.end method

.method private static fromController(Landroid/view/InputEvent;)Z
    .locals 4

    .line 118
    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->forced()Z

    move-result v0

    const/4 v1, 0x1

    if-eqz v0, :cond_0

    return v1

    .line 119
    :cond_0
    invoke-virtual {p0}, Landroid/view/InputEvent;->getSource()I

    move-result v0

    .line 120
    invoke-static {v0}, Lcom/apkvision/mc4av/Gamepad;->isControllerSource(I)Z

    move-result v2

    const/4 v3, 0x0

    if-nez v2, :cond_2

    const/16 v2, 0x201

    and-int/2addr v0, v2

    if-ne v0, v2, :cond_1

    goto :goto_0

    :cond_1
    move v0, v3

    goto :goto_1

    :cond_2
    :goto_0
    move v0, v1

    .line 122
    :goto_1
    if-eqz v0, :cond_3

    invoke-virtual {p0}, Landroid/view/InputEvent;->getDevice()Landroid/view/InputDevice;

    move-result-object p0

    invoke-static {p0}, Lcom/apkvision/mc4av/Gamepad;->isController(Landroid/view/InputDevice;)Z

    move-result p0

    if-eqz p0, :cond_3

    goto :goto_2

    :cond_3
    move v1, v3

    :goto_2
    return v1
.end method

.method private static hasStick(Landroid/view/InputDevice;)Z
    .locals 3

    .line 106
    const/4 v0, 0x0

    const v1, 0x1000010

    invoke-virtual {p0, v0, v1}, Landroid/view/InputDevice;->getMotionRange(II)Landroid/view/InputDevice$MotionRange;

    move-result-object v2

    if-eqz v2, :cond_0

    .line 107
    const/4 v2, 0x1

    invoke-virtual {p0, v2, v1}, Landroid/view/InputDevice;->getMotionRange(II)Landroid/view/InputDevice$MotionRange;

    move-result-object p0

    if-eqz p0, :cond_0

    move v0, v2

    goto :goto_0

    :cond_0
    nop

    .line 106
    :goto_0
    return v0
.end method

.method private static isController(Landroid/view/InputDevice;)Z
    .locals 2

    .line 101
    const/4 v0, 0x0

    if-eqz p0, :cond_3

    invoke-virtual {p0}, Landroid/view/InputDevice;->isVirtual()Z

    move-result v1

    if-nez v1, :cond_3

    invoke-virtual {p0}, Landroid/view/InputDevice;->getSources()I

    move-result v1

    invoke-static {v1}, Lcom/apkvision/mc4av/Gamepad;->isControllerSource(I)Z

    move-result v1

    if-nez v1, :cond_0

    goto :goto_0

    .line 102
    :cond_0
    invoke-virtual {p0}, Landroid/view/InputDevice;->isExternal()Z

    move-result v1

    if-nez v1, :cond_1

    invoke-static {p0}, Lcom/apkvision/mc4av/Gamepad;->hasStick(Landroid/view/InputDevice;)Z

    move-result p0

    if-eqz p0, :cond_2

    :cond_1
    const/4 v0, 0x1

    :cond_2
    return v0

    .line 101
    :cond_3
    :goto_0
    return v0
.end method

.method private static isControllerSource(I)Z
    .locals 2

    .line 91
    and-int/lit16 v0, p0, 0x401

    const/16 v1, 0x401

    if-eq v0, v1, :cond_1

    const v0, 0x1000010

    and-int/2addr p0, v0

    if-ne p0, v0, :cond_0

    goto :goto_0

    :cond_0
    const/4 p0, 0x0

    goto :goto_1

    :cond_1
    :goto_0
    const/4 p0, 0x1

    :goto_1
    return p0
.end method

.method private static key(IZ)V
    .locals 1

    .line 176
    sget-object v0, Lcom/apkvision/mc4av/Gamepad;->EVENTS:Ljava/util/concurrent/ConcurrentLinkedQueue;

    xor-int/lit8 p1, p1, 0x1

    filled-new-array {p1, p0}, [I

    move-result-object p0

    invoke-virtual {v0, p0}, Ljava/util/concurrent/ConcurrentLinkedQueue;->add(Ljava/lang/Object;)Z

    .line 177
    return-void
.end method

.method private static mapKey(I)I
    .locals 0

    .line 161
    sparse-switch p0, :sswitch_data_0

    .line 171
    return p0

    .line 166
    :sswitch_0
    const/16 p0, 0x6c

    return p0

    .line 170
    :sswitch_1
    const/4 p0, 0x4

    return p0

    .line 165
    :sswitch_2
    const/16 p0, 0x67

    return p0

    .line 164
    :sswitch_3
    const/16 p0, 0x66

    return p0

    .line 163
    :sswitch_4
    const/16 p0, 0x7b

    return p0

    .line 162
    :sswitch_5
    const/16 p0, 0x17

    return p0

    nop

    :sswitch_data_0
    .sparse-switch
        0x60 -> :sswitch_5
        0x61 -> :sswitch_4
        0x68 -> :sswitch_3
        0x69 -> :sswitch_2
        0x6d -> :sswitch_1
        0x6e -> :sswitch_0
    .end sparse-switch
.end method

.method public static mode()I
    .locals 1

    .line 63
    sget v0, Lcom/apkvision/mc4av/Gamepad;->engineMode:I

    return v0
.end method

.method public static onFrame()V
    .locals 13

    .line 238
    sget v0, Lcom/apkvision/mc4av/Gamepad;->pendingMode:I

    const/4 v1, -0x1

    if-ltz v0, :cond_0

    sget v0, Lcom/apkvision/mc4av/Gamepad;->pendingMode:I

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->nativeSetIsMogaConnected(I)Z

    move-result v0

    if-eqz v0, :cond_0

    sput v1, Lcom/apkvision/mc4av/Gamepad;->pendingMode:I

    .line 239
    :cond_0
    const-wide/16 v2, 0x0

    move-wide v4, v2

    .line 240
    :cond_1
    :goto_0
    sget-object v0, Lcom/apkvision/mc4av/Gamepad;->held:[I

    if-eqz v0, :cond_2

    sget-object v0, Lcom/apkvision/mc4av/Gamepad;->held:[I

    goto :goto_1

    :cond_2
    sget-object v0, Lcom/apkvision/mc4av/Gamepad;->EVENTS:Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-virtual {v0}, Ljava/util/concurrent/ConcurrentLinkedQueue;->poll()Ljava/lang/Object;

    move-result-object v0

    check-cast v0, [I

    :goto_1
    if-eqz v0, :cond_9

    .line 241
    const/4 v6, 0x0

    sput-object v6, Lcom/apkvision/mc4av/Gamepad;->held:[I

    .line 242
    const/4 v6, 0x0

    aget v7, v0, v6

    const-wide/16 v8, 0x1

    const/4 v10, 0x1

    if-ne v7, v10, :cond_3

    aget v7, v0, v10

    and-int/lit8 v7, v7, 0x3f

    shl-long v11, v8, v7

    and-long/2addr v11, v4

    cmp-long v7, v11, v2

    if-eqz v7, :cond_3

    .line 243
    sput-object v0, Lcom/apkvision/mc4av/Gamepad;->held:[I

    .line 244
    goto :goto_3

    .line 246
    :cond_3
    aget v7, v0, v6

    if-nez v7, :cond_4

    aget v7, v0, v10

    and-int/lit8 v7, v7, 0x3f

    shl-long v7, v8, v7

    or-long/2addr v4, v7

    .line 247
    :cond_4
    aget v7, v0, v6

    packed-switch v7, :pswitch_data_0

    .line 267
    goto :goto_0

    .line 249
    :pswitch_0
    aget v0, v0, v10

    sput v0, Lcom/apkvision/mc4av/Gamepad;->engineMode:I

    .line 251
    sget v0, Lcom/apkvision/mc4av/Gamepad;->engineMode:I

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->nativeSetIsMogaConnected(I)Z

    move-result v0

    if-nez v0, :cond_5

    sget v0, Lcom/apkvision/mc4av/Gamepad;->engineMode:I

    sput v0, Lcom/apkvision/mc4av/Gamepad;->pendingMode:I

    .line 252
    :cond_5
    sget v0, Lcom/apkvision/mc4av/Gamepad;->engineMode:I

    if-nez v0, :cond_1

    .line 253
    const/4 v0, 0x0

    invoke-static {v0, v0, v1}, Lcom/gameloft/glf/GL2JNILib;->nativeSetTouchPadDT(FFI)V

    .line 254
    invoke-static {v0, v0, v1}, Lcom/gameloft/glf/GL2JNILib;->nativeSetTouchPadDTLeft(FFI)V

    .line 255
    invoke-static {v6}, Lcom/gameloft/glf/GL2JNILib;->nativeSetDoubleUp(Z)V

    .line 256
    invoke-static {v6}, Lcom/gameloft/glf/GL2JNILib;->nativeSetDoubleDn(Z)V

    goto :goto_0

    .line 261
    :pswitch_1
    aget v7, v0, v6

    if-nez v7, :cond_6

    move v6, v10

    .line 262
    :cond_6
    aget v7, v0, v10

    const/16 v8, 0x6a

    if-ne v7, v8, :cond_7

    invoke-static {v6}, Lcom/gameloft/glf/GL2JNILib;->nativeSetDoubleUp(Z)V

    goto :goto_2

    .line 263
    :cond_7
    aget v7, v0, v10

    const/16 v8, 0x6b

    if-ne v7, v8, :cond_8

    invoke-static {v6}, Lcom/gameloft/glf/GL2JNILib;->nativeSetDoubleDn(Z)V

    .line 264
    :cond_8
    :goto_2
    aget v0, v0, v10

    invoke-static {v0, v6}, Lcom/gameloft/glf/GL2JNILib;->keyboardEvent(IZ)V

    .line 265
    goto :goto_0

    .line 270
    :cond_9
    :goto_3
    sget v0, Lcom/apkvision/mc4av/Gamepad;->engineMode:I

    if-eqz v0, :cond_a

    .line 271
    sget v0, Lcom/apkvision/mc4av/Gamepad;->rightX:F

    sget v2, Lcom/apkvision/mc4av/Gamepad;->rightY:F

    invoke-static {v0, v2, v1}, Lcom/gameloft/glf/GL2JNILib;->nativeSetTouchPadDT(FFI)V

    .line 272
    sget v0, Lcom/apkvision/mc4av/Gamepad;->leftX:F

    sget v2, Lcom/apkvision/mc4av/Gamepad;->leftY:F

    invoke-static {v0, v2, v1}, Lcom/gameloft/glf/GL2JNILib;->nativeSetTouchPadDTLeft(FFI)V

    .line 274
    :cond_a
    return-void

    :pswitch_data_0
    .packed-switch 0x0
        :pswitch_1
        :pswitch_1
        :pswitch_0
    .end packed-switch
.end method

.method public static onKey(ILandroid/view/KeyEvent;Z)Z
    .locals 1

    .line 147
    if-eqz p1, :cond_3

    invoke-static {p1}, Lcom/apkvision/mc4av/Gamepad;->fromController(Landroid/view/InputEvent;)Z

    move-result v0

    if-nez v0, :cond_0

    goto :goto_0

    .line 148
    :cond_0
    const/4 v0, 0x1

    if-eqz p2, :cond_1

    invoke-static {v0}, Lcom/apkvision/mc4av/Gamepad;->setActive(Z)V

    .line 149
    :cond_1
    invoke-static {p0}, Lcom/apkvision/mc4av/Gamepad;->mapKey(I)I

    move-result p0

    .line 150
    if-eqz p0, :cond_2

    invoke-virtual {p1}, Landroid/view/KeyEvent;->getRepeatCount()I

    move-result p1

    if-nez p1, :cond_2

    invoke-static {p0, p2}, Lcom/apkvision/mc4av/Gamepad;->key(IZ)V

    .line 151
    :cond_2
    return v0

    .line 147
    :cond_3
    :goto_0
    const/4 p0, 0x0

    return p0
.end method

.method public static onMotion(Landroid/view/MotionEvent;)Z
    .locals 13

    .line 181
    invoke-virtual {p0}, Landroid/view/MotionEvent;->getSource()I

    move-result v0

    const v1, 0x1000010

    and-int/2addr v0, v1

    const/4 v2, 0x0

    if-ne v0, v1, :cond_c

    .line 182
    invoke-virtual {p0}, Landroid/view/MotionEvent;->getAction()I

    move-result v0

    const/4 v1, 0x2

    if-ne v0, v1, :cond_c

    invoke-static {p0}, Lcom/apkvision/mc4av/Gamepad;->fromController(Landroid/view/InputEvent;)Z

    move-result v0

    if-nez v0, :cond_0

    goto/16 :goto_4

    .line 185
    :cond_0
    invoke-virtual {p0, v2}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v0

    const/4 v1, 0x1

    invoke-virtual {p0, v1}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v2

    .line 186
    const/16 v3, 0xf

    invoke-virtual {p0, v3}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v3

    const/16 v4, 0x10

    invoke-virtual {p0, v4}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v4

    .line 187
    const/16 v5, 0x11

    invoke-virtual {p0, v5}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v5

    const/16 v6, 0x17

    invoke-virtual {p0, v6}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v6

    invoke-static {v5, v6}, Ljava/lang/Math;->max(FF)F

    move-result v5

    .line 188
    const/16 v6, 0x12

    invoke-virtual {p0, v6}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v6

    const/16 v7, 0x16

    invoke-virtual {p0, v7}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v8

    invoke-static {v6, v8}, Ljava/lang/Math;->max(FF)F

    move-result v6

    .line 189
    const/16 v8, 0xb

    invoke-virtual {p0, v8}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v8

    const/16 v9, 0xe

    invoke-virtual {p0, v9}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v9

    .line 190
    const/16 v10, 0xc

    invoke-virtual {p0, v10}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result v10

    const/16 v11, 0xd

    invoke-virtual {p0, v11}, Landroid/view/MotionEvent;->getAxisValue(I)F

    move-result p0

    .line 191
    invoke-static {v10}, Ljava/lang/Math;->abs(F)F

    move-result v11

    invoke-static {v8}, Ljava/lang/Math;->abs(F)F

    move-result v12

    cmpl-float v11, v11, v12

    if-lez v11, :cond_1

    move v8, v10

    .line 192
    :cond_1
    invoke-static {p0}, Ljava/lang/Math;->abs(F)F

    move-result v10

    invoke-static {v9}, Ljava/lang/Math;->abs(F)F

    move-result v11

    cmpl-float v10, v10, v11

    if-lez v10, :cond_2

    move v9, p0

    .line 194
    :cond_2
    invoke-static {v0}, Ljava/lang/Math;->abs(F)F

    move-result p0

    invoke-static {v2}, Ljava/lang/Math;->abs(F)F

    move-result v10

    invoke-static {p0, v10}, Ljava/lang/Math;->max(FF)F

    move-result p0

    invoke-static {v3}, Ljava/lang/Math;->abs(F)F

    move-result v10

    invoke-static {v4}, Ljava/lang/Math;->abs(F)F

    move-result v11

    invoke-static {v10, v11}, Ljava/lang/Math;->max(FF)F

    move-result v10

    invoke-static {p0, v10}, Ljava/lang/Math;->max(FF)F

    move-result p0

    .line 195
    invoke-static {v5, v6}, Ljava/lang/Math;->max(FF)F

    move-result v10

    invoke-static {v8}, Ljava/lang/Math;->abs(F)F

    move-result v11

    invoke-static {v9}, Ljava/lang/Math;->abs(F)F

    move-result v12

    invoke-static {v11, v12}, Ljava/lang/Math;->max(FF)F

    move-result v11

    invoke-static {v10, v11}, Ljava/lang/Math;->max(FF)F

    move-result v10

    .line 194
    invoke-static {p0, v10}, Ljava/lang/Math;->max(FF)F

    move-result p0

    .line 196
    const/high16 v10, 0x3f000000    # 0.5f

    cmpl-float p0, p0, v10

    if-lez p0, :cond_3

    invoke-static {v1}, Lcom/apkvision/mc4av/Gamepad;->setActive(Z)V

    .line 197
    :cond_3
    sget-boolean p0, Lcom/apkvision/mc4av/Gamepad;->active:Z

    if-nez p0, :cond_4

    return v1

    .line 202
    :cond_4
    invoke-static {v0}, Ljava/lang/Math;->abs(F)F

    move-result p0

    const v10, 0x3e19999a    # 0.15f

    cmpl-float p0, p0, v10

    const/4 v11, 0x0

    if-lez p0, :cond_5

    move p0, v0

    goto :goto_0

    :cond_5
    move p0, v11

    :goto_0
    sput p0, Lcom/apkvision/mc4av/Gamepad;->leftX:F

    .line 203
    invoke-static {v2}, Ljava/lang/Math;->abs(F)F

    move-result p0

    cmpl-float p0, p0, v10

    if-lez p0, :cond_6

    neg-float p0, v2

    goto :goto_1

    :cond_6
    move p0, v11

    :goto_1
    sput p0, Lcom/apkvision/mc4av/Gamepad;->leftY:F

    .line 204
    invoke-static {v9}, Ljava/lang/Math;->abs(F)F

    move-result p0

    cmpl-float p0, p0, v10

    if-lez p0, :cond_7

    goto :goto_2

    :cond_7
    move v9, v11

    :goto_2
    sput v9, Lcom/apkvision/mc4av/Gamepad;->rightY:F

    .line 205
    invoke-static {v8}, Ljava/lang/Math;->abs(F)F

    move-result p0

    cmpl-float p0, p0, v10

    if-lez p0, :cond_8

    goto :goto_3

    :cond_8
    sget p0, Lcom/apkvision/mc4av/Gamepad;->rightY:F

    cmpl-float p0, p0, v11

    if-eqz p0, :cond_9

    const v8, 0x38d1b717    # 1.0E-4f

    goto :goto_3

    :cond_9
    move v8, v11

    :goto_3
    sput v8, Lcom/apkvision/mc4av/Gamepad;->rightX:F

    .line 207
    invoke-static {v3}, Ljava/lang/Math;->abs(F)F

    move-result p0

    invoke-static {v0}, Ljava/lang/Math;->abs(F)F

    move-result v8

    cmpl-float p0, p0, v8

    if-lez p0, :cond_a

    move v0, v3

    :cond_a
    invoke-static {v4}, Ljava/lang/Math;->abs(F)F

    move-result p0

    invoke-static {v2}, Ljava/lang/Math;->abs(F)F

    move-result v3

    cmpl-float p0, p0, v3

    if-lez p0, :cond_b

    move v2, v4

    .line 208
    :cond_b
    sget-boolean p0, Lcom/apkvision/mc4av/Gamepad;->up:Z

    neg-float v3, v2

    const/16 v4, 0x13

    invoke-static {p0, v3, v4}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result p0

    sput-boolean p0, Lcom/apkvision/mc4av/Gamepad;->up:Z

    .line 209
    sget-boolean p0, Lcom/apkvision/mc4av/Gamepad;->down:Z

    const/16 v3, 0x14

    invoke-static {p0, v2, v3}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result p0

    sput-boolean p0, Lcom/apkvision/mc4av/Gamepad;->down:Z

    .line 210
    sget-boolean p0, Lcom/apkvision/mc4av/Gamepad;->left:Z

    neg-float v2, v0

    const/16 v3, 0x15

    invoke-static {p0, v2, v3}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result p0

    sput-boolean p0, Lcom/apkvision/mc4av/Gamepad;->left:Z

    .line 211
    sget-boolean p0, Lcom/apkvision/mc4av/Gamepad;->right:Z

    invoke-static {p0, v0, v7}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result p0

    sput-boolean p0, Lcom/apkvision/mc4av/Gamepad;->right:Z

    .line 212
    sget-boolean p0, Lcom/apkvision/mc4av/Gamepad;->l2:Z

    const/16 v0, 0x66

    invoke-static {p0, v5, v0}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result p0

    sput-boolean p0, Lcom/apkvision/mc4av/Gamepad;->l2:Z

    .line 213
    sget-boolean p0, Lcom/apkvision/mc4av/Gamepad;->r2:Z

    const/16 v0, 0x67

    invoke-static {p0, v6, v0}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result p0

    sput-boolean p0, Lcom/apkvision/mc4av/Gamepad;->r2:Z

    .line 214
    return v1

    .line 183
    :cond_c
    :goto_4
    return v2
.end method

.method public static onTouch(Landroid/view/MotionEvent;)V
    .locals 1

    .line 139
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->active:Z

    if-eqz v0, :cond_0

    invoke-virtual {p0}, Landroid/view/MotionEvent;->getActionMasked()I

    move-result p0

    if-nez p0, :cond_0

    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->forced()Z

    move-result p0

    if-nez p0, :cond_0

    const/4 p0, 0x0

    invoke-static {p0}, Lcom/apkvision/mc4av/Gamepad;->setActive(Z)V

    .line 140
    :cond_0
    return-void
.end method

.method private static releaseAxes()V
    .locals 3

    .line 224
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->up:Z

    const/16 v1, 0x13

    const/4 v2, 0x0

    invoke-static {v0, v2, v1}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result v0

    sput-boolean v0, Lcom/apkvision/mc4av/Gamepad;->up:Z

    .line 225
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->down:Z

    const/16 v1, 0x14

    invoke-static {v0, v2, v1}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result v0

    sput-boolean v0, Lcom/apkvision/mc4av/Gamepad;->down:Z

    .line 226
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->left:Z

    const/16 v1, 0x15

    invoke-static {v0, v2, v1}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result v0

    sput-boolean v0, Lcom/apkvision/mc4av/Gamepad;->left:Z

    .line 227
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->right:Z

    const/16 v1, 0x16

    invoke-static {v0, v2, v1}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result v0

    sput-boolean v0, Lcom/apkvision/mc4av/Gamepad;->right:Z

    .line 228
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->l2:Z

    const/16 v1, 0x66

    invoke-static {v0, v2, v1}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result v0

    sput-boolean v0, Lcom/apkvision/mc4av/Gamepad;->l2:Z

    .line 229
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->r2:Z

    const/16 v1, 0x67

    invoke-static {v0, v2, v1}, Lcom/apkvision/mc4av/Gamepad;->axis(ZFI)Z

    move-result v0

    sput-boolean v0, Lcom/apkvision/mc4av/Gamepad;->r2:Z

    .line 230
    return-void
.end method

.method private static setActive(Z)V
    .locals 2

    .line 127
    sget-boolean v0, Lcom/apkvision/mc4av/Gamepad;->active:Z

    if-ne p0, v0, :cond_0

    return-void

    .line 128
    :cond_0
    sput-boolean p0, Lcom/apkvision/mc4av/Gamepad;->active:Z

    .line 129
    if-nez p0, :cond_1

    .line 130
    const/4 v0, 0x0

    sput v0, Lcom/apkvision/mc4av/Gamepad;->rightY:F

    sput v0, Lcom/apkvision/mc4av/Gamepad;->rightX:F

    sput v0, Lcom/apkvision/mc4av/Gamepad;->leftY:F

    sput v0, Lcom/apkvision/mc4av/Gamepad;->leftX:F

    .line 131
    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->releaseAxes()V

    .line 133
    :cond_1
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "comandi: "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    if-eqz p0, :cond_2

    const-string v1, "joypad"

    goto :goto_0

    :cond_2
    const-string v1, "touch"

    :goto_0
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    const-string v1, "MC4"

    invoke-static {v1, v0}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 134
    sget-object v0, Lcom/apkvision/mc4av/Gamepad;->EVENTS:Ljava/util/concurrent/ConcurrentLinkedQueue;

    if-eqz p0, :cond_3

    const/4 p0, 0x6

    goto :goto_1

    :cond_3
    const/4 p0, 0x0

    :goto_1
    const/4 v1, 0x2

    filled-new-array {v1, p0}, [I

    move-result-object p0

    invoke-virtual {v0, p0}, Ljava/util/concurrent/ConcurrentLinkedQueue;->add(Ljava/lang/Object;)Z

    .line 135
    return-void
.end method
