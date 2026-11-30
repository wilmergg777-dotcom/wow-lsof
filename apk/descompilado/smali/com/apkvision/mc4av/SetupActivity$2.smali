.class Lcom/apkvision/mc4av/SetupActivity$2;
.super Ljava/lang/Object;
.source "SetupActivity.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/apkvision/mc4av/SetupActivity;->extract(Ljava/io/File;)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/apkvision/mc4av/SetupActivity;

.field final synthetic val$percent:I


# direct methods
.method constructor <init>(Lcom/apkvision/mc4av/SetupActivity;I)V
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

    .line 127
    iput-object p1, p0, Lcom/apkvision/mc4av/SetupActivity$2;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    iput p2, p0, Lcom/apkvision/mc4av/SetupActivity$2;->val$percent:I

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 3

    .line 130
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$2;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    invoke-static {v0}, Lcom/apkvision/mc4av/SetupActivity;->access$300(Lcom/apkvision/mc4av/SetupActivity;)Landroid/widget/ProgressBar;

    move-result-object v0

    iget v1, p0, Lcom/apkvision/mc4av/SetupActivity$2;->val$percent:I

    invoke-virtual {v0, v1}, Landroid/widget/ProgressBar;->setProgress(I)V

    .line 131
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$2;->this$0:Lcom/apkvision/mc4av/SetupActivity;

    invoke-static {v0}, Lcom/apkvision/mc4av/SetupActivity;->access$200(Lcom/apkvision/mc4av/SetupActivity;)Landroid/widget/TextView;

    move-result-object v0

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "Preparing game files\u2026 "

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget v2, p0, Lcom/apkvision/mc4av/SetupActivity$2;->val$percent:I

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, "%"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    .line 132
    return-void
.end method
