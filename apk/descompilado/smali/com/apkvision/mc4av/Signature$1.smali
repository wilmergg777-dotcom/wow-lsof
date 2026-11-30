.class Lcom/apkvision/mc4av/Signature$1;
.super Ljava/lang/Object;
.source "Signature.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/apkvision/mc4av/Signature;->onMenu(Z)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic val$menu:Z


# direct methods
.method constructor <init>(Z)V
    .locals 0
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 73
    iput-boolean p1, p0, Lcom/apkvision/mc4av/Signature$1;->val$menu:Z

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 1

    .line 76
    iget-boolean v0, p0, Lcom/apkvision/mc4av/Signature$1;->val$menu:Z

    if-eqz v0, :cond_0

    invoke-static {}, Lcom/apkvision/mc4av/Signature;->access$000()V

    goto :goto_0

    .line 77
    :cond_0
    invoke-static {}, Lcom/apkvision/mc4av/Signature;->access$100()V

    .line 78
    :goto_0
    return-void
.end method
