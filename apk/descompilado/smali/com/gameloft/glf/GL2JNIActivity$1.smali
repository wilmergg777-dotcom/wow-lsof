.class Lcom/gameloft/glf/GL2JNIActivity$1;
.super Ljava/lang/Object;
.source "GL2JNIActivity.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gameloft/glf/GL2JNIActivity;->sendKey(IZ)Z
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/gameloft/glf/GL2JNIActivity;

.field final synthetic val$down:Z

.field final synthetic val$keyCode:I


# direct methods
.method constructor <init>(Lcom/gameloft/glf/GL2JNIActivity;IZ)V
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

    .line 128
    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIActivity$1;->this$0:Lcom/gameloft/glf/GL2JNIActivity;

    iput p2, p0, Lcom/gameloft/glf/GL2JNIActivity$1;->val$keyCode:I

    iput-boolean p3, p0, Lcom/gameloft/glf/GL2JNIActivity$1;->val$down:Z

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 2

    .line 131
    iget v0, p0, Lcom/gameloft/glf/GL2JNIActivity$1;->val$keyCode:I

    iget-boolean v1, p0, Lcom/gameloft/glf/GL2JNIActivity$1;->val$down:Z

    invoke-static {v0, v1}, Lcom/gameloft/glf/GL2JNILib;->keyboardEvent(IZ)V

    .line 132
    return-void
.end method
