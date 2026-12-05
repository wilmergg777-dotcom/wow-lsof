.class Lcom/apkvision/mc4av/SetupActivity$1;
.super Ljava/lang/Object;
.source "SetupActivity.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/apkvision/mc4av/SetupActivity;->onCreate(Landroid/os/Bundle;)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/apkvision/mc4av/SetupActivity;

.field final synthetic val$dataDir:Ljava/io/File;


# direct methods
.method constructor <init>(Lcom/apkvision/mc4av/SetupActivity;Ljava/io/File;)V
    .locals 0
    .annotation system Ldalvik/annotation/MethodParameters;
        accessFlags = {
            0x8010,
            0x1010
        }
        names = {
            null,
            null
        }
    .end annotation

    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 63
    iput-object p1, p0, Lcom/apkvision/mc4av/SetupActivity$1;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    iput-object p2, p0, Lcom/apkvision/mc4av/SetupActivity$1;->val$dataDir:Ljava/io/File;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 3

    .line 67
    :try_start_0
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$1;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    iget-object v1, p0, Lcom/apkvision/mc4av/SetupActivity$1;->val$dataDir:Ljava/io/File;

    invoke-static {v0, v1}, Lcom/apkvision/mc4av/SetupActivity;->access$000(Lcom/apkvision/mc4av/SetupActivity;Ljava/io/File;)V

    .line 68
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$1;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    new-instance v1, Lcom/apkvision/mc4av/SetupActivity$1$1;

    invoke-direct {v1, p0}, Lcom/apkvision/mc4av/SetupActivity$1$1;-><init>(Lcom/apkvision/mc4av/SetupActivity$1;)V

    invoke-virtual {v0, v1}, Lcom/apkvision/mc4av/SetupActivity;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_0

    .line 83
    goto :goto_0

    .line 74
    :catch_0
    move-exception v0

    .line 75
    const-string v1, "MC4"

    const-string v2, "estrazione dati fallita"

    invoke-static {v1, v2, v0}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    .line 76
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$1;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    new-instance v1, Lcom/apkvision/mc4av/SetupActivity$1$2;

    invoke-direct {v1, p0}, Lcom/apkvision/mc4av/SetupActivity$1$2;-><init>(Lcom/apkvision/mc4av/SetupActivity$1;)V

    invoke-virtual {v0, v1}, Lcom/apkvision/mc4av/SetupActivity;->runOnUiThread(Ljava/lang/Runnable;)V

    .line 84
    :goto_0
    return-void
.end method
