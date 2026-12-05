.class Lorg/apkvision/mc4/Entry$1;
.super Ljava/lang/Object;
.source "Entry.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lorg/apkvision/mc4/Entry;->onActivityResumed(Landroid/app/Activity;)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field retries:I

.field final synthetic this$0:Lorg/apkvision/mc4/Entry;

.field final synthetic val$activity:Landroid/app/Activity;

.field final synthetic val$handler:Landroid/os/Handler;


# direct methods
.method constructor <init>(Lorg/apkvision/mc4/Entry;Landroid/app/Activity;Landroid/os/Handler;)V
    .locals 0
    .annotation system Ldalvik/annotation/MethodParameters;
        accessFlags = {
            0x8010,
            0x1010,
            0x1010
        }
        names = {
            null,
            null,
            null
        }
    .end annotation

    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 33
    iput-object p1, p0, Lorg/apkvision/mc4/Entry$1;->this$0:Lorg/apkvision/mc4/Entry;

    iput-object p2, p0, Lorg/apkvision/mc4/Entry$1;->val$activity:Landroid/app/Activity;

    iput-object p3, p0, Lorg/apkvision/mc4/Entry$1;->val$handler:Landroid/os/Handler;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 3

    .line 36
    invoke-static {}, Lorg/apkvision/mc4/Entry;->access$000()Z

    move-result v0

    if-nez v0, :cond_2

    invoke-static {}, Lorg/apkvision/mc4/Entry;->access$100()Ljava/lang/ref/WeakReference;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/ref/WeakReference;->get()Ljava/lang/Object;

    move-result-object v0

    iget-object v1, p0, Lorg/apkvision/mc4/Entry$1;->val$activity:Landroid/app/Activity;

    if-ne v0, v1, :cond_2

    invoke-virtual {v1}, Landroid/app/Activity;->isFinishing()Z

    move-result v0

    if-nez v0, :cond_2

    iget-object v0, p0, Lorg/apkvision/mc4/Entry$1;->val$activity:Landroid/app/Activity;

    invoke-virtual {v0}, Landroid/app/Activity;->isDestroyed()Z

    move-result v0

    if-eqz v0, :cond_0

    goto :goto_0

    .line 37
    :cond_0
    iget-object v0, p0, Lorg/apkvision/mc4/Entry$1;->val$activity:Landroid/app/Activity;

    invoke-virtual {v0}, Landroid/app/Activity;->hasWindowFocus()Z

    move-result v0

    if-nez v0, :cond_1

    .line 38
    iget v0, p0, Lorg/apkvision/mc4/Entry$1;->retries:I

    add-int/lit8 v1, v0, 0x1

    iput v1, p0, Lorg/apkvision/mc4/Entry$1;->retries:I

    const/16 v1, 0x14

    if-ge v0, v1, :cond_2

    iget-object v0, p0, Lorg/apkvision/mc4/Entry$1;->val$handler:Landroid/os/Handler;

    const-wide/16 v1, 0xfa

    invoke-virtual {v0, p0, v1, v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void

    .line 41
    :cond_1
    iget-object p0, p0, Lorg/apkvision/mc4/Entry$1;->val$activity:Landroid/app/Activity;

    const-string v0, "APKVISION.ORG"

    const/4 v1, 0x1

    invoke-static {p0, v0, v1}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p0

    invoke-virtual {p0}, Landroid/widget/Toast;->show()V

    .line 42
    invoke-static {v1}, Lorg/apkvision/mc4/Entry;->access$002(Z)Z

    .line 43
    const-string p0, "AV-IM3"

    const-string v0, "ready"

    invoke-static {p0, v0}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    :cond_2
    :goto_0
    return-void
.end method
