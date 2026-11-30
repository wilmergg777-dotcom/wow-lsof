.class Lcom/gameloft/glf/GL2JNIActivity$3;
.super Ljava/lang/Object;
.source "GL2JNIActivity.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gameloft/glf/GL2JNIActivity;->exitGame()V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# direct methods
.method constructor <init>()V
    .locals 0

    .line 187
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 1

    .line 190
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIActivity;->finish()V

    .line 191
    invoke-static {}, Landroid/os/Process;->myPid()I

    move-result v0

    invoke-static {v0}, Landroid/os/Process;->killProcess(I)V

    .line 192
    return-void
.end method
