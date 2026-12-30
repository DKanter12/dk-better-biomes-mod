package com.dk.betterbiomes.mixin;

import com.dk.betterbiomes.entity.ButtercupCow;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.animal.Bee;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.List;

/**
 * Bee$BeePollinateGoal (mojmap-имя ванильного «BeeGoToFlowerGoal») — goal,
 * который ищет ближайший цветок (findNearbyFlower, радиус 5) и запускает
 * цикл опыления.
 *
 * Минимально-инвазивная логика: если у пчелы ещё нет savedFlowerPos, и она
 * не несёт нектар, и не идёт дождь — ищем взрослых ButtercupCow в радиусе 8.
 * Если корова найдена: setSavedFlowerPos(cow.blockPosition()) + навигация
 * к ней и cancel(true) — дальше работает стандартный pollinate-цикл
 * (пчела подлетает, «опыляет» ~20 с, получает нектар и летит в улей).
 * Валидность «цветка» на позиции коровы обеспечивает BeeMixin#isFlowerValid.
 *
 * Внешняя ссылка на Bee захватывается из конструктора внутреннего класса
 * (дескриптор стабилен, в отличие от имени синтетического поля field_20377).
 */
@Mixin(targets = "net.minecraft.world.entity.animal.Bee$BeePollinateGoal")
public abstract class BeePollinateGoalMixin {

    @Unique
    private Bee betterbiomes$bee;

    @Inject(method = "<init>(Lnet/minecraft/world/entity/animal/Bee;)V", at = @At("TAIL"))
    private void betterbiomes$captureBee(Bee bee, CallbackInfo ci) {
        this.betterbiomes$bee = bee;
    }

    @Inject(method = "canBeeUse", at = @At("HEAD"), cancellable = true)
    private void betterbiomes$findButtercupCow(CallbackInfoReturnable<Boolean> cir) {
        Bee bee = this.betterbiomes$bee;
        if (bee == null || bee.hasNectar() || bee.hasSavedFlowerPos() || bee.level().isRaining()) {
            return;
        }

        List<ButtercupCow> cows = bee.level().getEntitiesOfClass(
                ButtercupCow.class,
                bee.getBoundingBox().inflate(8.0D),
                cow -> cow.isAlive() && !cow.isBaby());
        if (cows.isEmpty()) {
            return;
        }

        ButtercupCow nearest = null;
        double bestDistSqr = Double.MAX_VALUE;
        for (ButtercupCow cow : cows) {
            double distSqr = cow.distanceToSqr(bee);
            if (distSqr < bestDistSqr) {
                bestDistSqr = distSqr;
                nearest = cow;
            }
        }

        BlockPos cowPos = nearest.blockPosition();
        bee.setSavedFlowerPos(cowPos);
        bee.getNavigation().moveTo(
                (double) cowPos.getX() + 0.5D,
                (double) cowPos.getY() + 0.5D,
                (double) cowPos.getZ() + 0.5D,
                1.2F);
        cir.setReturnValue(true);
    }
}
