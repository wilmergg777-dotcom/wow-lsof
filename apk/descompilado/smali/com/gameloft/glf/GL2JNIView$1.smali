.class Lcom/gameloft/glf/GL2JNIView$1;
.super Ljava/lang/Object;
.source "GL2JNIView.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gameloft/glf/GL2JNIView;-><init>(Landroid/content/Context;)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/gameloft/glf/GL2JNIView;


# direct methods
.method constructor <init>(Lcom/gameloft/glf/GL2JNIView;)V
    .locals 0
    .annotation system Ldalvik/annotation/MethodParameters;
        accessFlags = {
            0x8010
        }
        names = {
            null
        }
    .end annotation

    .line 85
    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView$1;->this$0:Lcom/gameloft/glf/GL2JNIView;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 1

    .line 88
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView$1;->this$0:Lcom/gameloft/glf/GL2JNIView;

    invoke-static {v0}, Lcom/gameloft/glf/GL2JNIView;->access$000(Lcom/gameloft/glf/GL2JNIView;)V

    .line 89
    return-void
.end method
