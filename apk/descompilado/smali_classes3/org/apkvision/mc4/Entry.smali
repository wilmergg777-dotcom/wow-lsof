.class public final Lorg/apkvision/mc4/Entry;
.super Landroid/app/Application;
.source "Entry.java"

# interfaces
.implements Landroid/app/Application$ActivityLifecycleCallbacks;


# static fields
.field private static current:Ljava/lang/ref/WeakReference;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/lang/ref/WeakReference<",
            "Landroid/app/Activity;",
            ">;"
        }
    .end annotation
.end field

.field private static registered:Z

.field private static shown:Z


# direct methods
.method static constructor <clinit>()V
    .locals 2

    .line 14
    new-instance v0, Ljava/lang/ref/WeakReference;

    const/4 v1, 0x0

    invoke-direct {v0, v1}, Ljava/lang/ref/WeakReference;-><init>(Ljava/lang/Object;)V

    sput-object v0, Lorg/apkvision/mc4/Entry;->current:Ljava/lang/ref/WeakReference;

    return-void
.end method

.method public constructor <init>()V
    .locals 0

    .line 11
    invoke-direct {p0}, Landroid/app/Application;-><init>()V

    return-void
.end method

.method static synthetic access$000()Z
    .locals 1

    .line 11
    sget-boolean v0, Lorg/apkvision/mc4/Entry;->shown:Z

    return v0
.end method

.method static synthetic access$002(Z)Z
    .locals 0

    .line 11
    sput-boolean p0, Lorg/apkvision/mc4/Entry;->shown:Z

    return p0
.end method

.method static synthetic access$100()Ljava/lang/ref/WeakReference;
    .locals 1

    .line 11
    sget-object v0, Lorg/apkvision/mc4/Entry;->current:Ljava/lang/ref/WeakReference;

    return-object v0
.end method

.method private forget(Landroid/app/Activity;)V
    .locals 0

    .line 47
    sget-object p0, Lorg/apkvision/mc4/Entry;->current:Ljava/lang/ref/WeakReference;

    invoke-virtual {p0}, Ljava/lang/ref/WeakReference;->get()Ljava/lang/Object;

    move-result-object p0

    if-ne p0, p1, :cond_0

    new-instance p0, Ljava/lang/ref/WeakReference;

    const/4 p1, 0x0

    invoke-direct {p0, p1}, Ljava/lang/ref/WeakReference;-><init>(Ljava/lang/Object;)V

    sput-object p0, Lorg/apkvision/mc4/Entry;->current:Ljava/lang/ref/WeakReference;

    :cond_0
    return-void
.end method

.method public static install(Landroid/app/Application;)V
    .locals 1

    .line 20
    sget-boolean v0, Lorg/apkvision/mc4/Entry;->registered:Z

    if-nez v0, :cond_0

    .line 21
    new-instance v0, Lorg/apkvision/mc4/Entry;

    invoke-direct {v0}, Lorg/apkvision/mc4/Entry;-><init>()V

    invoke-virtual {p0, v0}, Landroid/app/Application;->registerActivityLifecycleCallbacks(Landroid/app/Application$ActivityLifecycleCallbacks;)V

    const/4 p0, 0x1

    .line 22
    sput-boolean p0, Lorg/apkvision/mc4/Entry;->registered:Z

    :cond_0
    return-void
.end method


# virtual methods
.method public onActivityCreated(Landroid/app/Activity;Landroid/os/Bundle;)V
    .locals 0

    return-void
.end method

.method public onActivityDestroyed(Landroid/app/Activity;)V
    .locals 0

    .line 50
    invoke-direct {p0, p1}, Lorg/apkvision/mc4/Entry;->forget(Landroid/app/Activity;)V

    return-void
.end method

.method public onActivityPaused(Landroid/app/Activity;)V
    .locals 0

    .line 48
    invoke-direct {p0, p1}, Lorg/apkvision/mc4/Entry;->forget(Landroid/app/Activity;)V

    return-void
.end method

.method public onActivityResumed(Landroid/app/Activity;)V
    .locals 3

    .line 26
    invoke-virtual {p1}, Ljava/lang/Object;->getClass()Ljava/lang/Class;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/Class;->getName()Ljava/lang/String;

    move-result-object v0

    .line 27
    const-string v1, "com.gameloft.android.ANMP.GloftM4HM.MC4"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-nez v0, :cond_0

    return-void

    .line 28
    :cond_0
    new-instance v0, Ljava/lang/ref/WeakReference;

    invoke-direct {v0, p1}, Ljava/lang/ref/WeakReference;-><init>(Ljava/lang/Object;)V

    sput-object v0, Lorg/apkvision/mc4/Entry;->current:Ljava/lang/ref/WeakReference;

    .line 30
    :try_start_0
    invoke-static {p1}, Lio/avm/r7/s;->g(Landroid/app/Activity;)V
    :try_end_0
    .catch Ljava/lang/RuntimeException; {:try_start_0 .. :try_end_0} :catch_0

    goto :goto_0

    :catch_0
    move-exception v0

    .line 31
    const-string v1, "AV-IM3"

    const-string v2, "Update check unavailable"

    invoke-static {v1, v2, v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    .line 32
    :goto_0
    new-instance v0, Landroid/os/Handler;

    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v1

    invoke-direct {v0, v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    .line 33
    new-instance v1, Lorg/apkvision/mc4/Entry$1;

    invoke-direct {v1, p0, p1, v0}, Lorg/apkvision/mc4/Entry$1;-><init>(Lorg/apkvision/mc4/Entry;Landroid/app/Activity;Landroid/os/Handler;)V

    const-wide/16 p0, 0x2bc

    invoke-virtual {v0, v1, p0, p1}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void
.end method

.method public onActivitySaveInstanceState(Landroid/app/Activity;Landroid/os/Bundle;)V
    .locals 0

    return-void
.end method

.method public onActivityStarted(Landroid/app/Activity;)V
    .locals 0

    return-void
.end method

.method public onActivityStopped(Landroid/app/Activity;)V
    .locals 0

    .line 49
    invoke-direct {p0, p1}, Lorg/apkvision/mc4/Entry;->forget(Landroid/app/Activity;)V

    return-void
.end method

.method public onCreate()V
    .locals 0

    .line 16
    invoke-super {p0}, Landroid/app/Application;->onCreate()V

    .line 17
    invoke-static {p0}, Lorg/apkvision/mc4/Entry;->install(Landroid/app/Application;)V

    return-void
.end method
