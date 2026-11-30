.class Lcom/apkvision/mc4av/SetupActivity$1$2;
.super Ljava/lang/Object;
.source "SetupActivity.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/apkvision/mc4av/SetupActivity$1;->run()V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$1:Lcom/apkvision/mc4av/SetupActivity$1;


# direct methods
.method constructor <init>(Lcom/apkvision/mc4av/SetupActivity$1;)V
    .locals 0
    .annotation system Ldalvik/annotation/MethodParameters;
        accessFlags = {
            0x8010
        }
        names = {
            null
        }
    .end annotation

    .line 76
    iput-object p1, p0, Lcom/apkvision/mc4av/SetupActivity$1$2;->this$1:Lcom/apkvision/mc4av/SetupActivity$1;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 2

    .line 79
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$1$2;->this$1:Lcom/apkvision/mc4av/SetupActivity$1;

    iget-object v0, v0, Lcom/apkvision/mc4av/SetupActivity$1;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    invoke-static {v0}, Lcom/apkvision/mc4av/SetupActivity;->access$200(Lcom/apkvision/mc4av/SetupActivity;)Landroid/widget/TextView;

    move-result-object v0

    const-string v1, "Could not prepare the game files.\nMake sure about 2 GB of storage are free, then reopen the app."

    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    .line 81
    return-void
.end method
