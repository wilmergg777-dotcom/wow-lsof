.class Lcom/gameloft/android/ANMP/GloftM4HM/MC4$1;
.super Ljava/lang/Object;
.source "MC4.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->Exit()V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# direct methods
.method constructor <init>()V
    .locals 0

    .line 320
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 1

    .line 323
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    invoke-virtual {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->finish()V

    .line 324
    invoke-static {}, Landroid/os/Process;->myPid()I

    move-result v0

    invoke-static {v0}, Landroid/os/Process;->killProcess(I)V

    .line 325
    return-void
.end method
